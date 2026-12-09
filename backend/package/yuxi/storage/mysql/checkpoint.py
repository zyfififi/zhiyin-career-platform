"""LangGraph checkpoint saver backed by MySQL.

The upstream Postgres saver relies on PostgreSQL JSONB/bytea operators and
cannot be pointed at MySQL by changing a URL.  This saver keeps the public
LangGraph async saver contract while storing typed checkpoint and write blobs
in ordinary MySQL tables.  It intentionally uses complete checkpoint blobs;
that keeps reconstruction correct without PostgreSQL-specific JSON operators.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Sequence
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncConnection

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import (
    WRITES_IDX_MAP,
    BaseCheckpointSaver,
    ChannelVersions,
    Checkpoint,
    CheckpointMetadata,
    CheckpointTuple,
    get_checkpoint_id,
    get_serializable_checkpoint_metadata,
)
from langgraph.checkpoint.serde.base import SerializerProtocol


class AsyncMySQLSaver(BaseCheckpointSaver[str]):
    """Persist LangGraph state in the configured MySQL database."""

    def __init__(self, engine: AsyncEngine, serde: SerializerProtocol | None = None) -> None:
        super().__init__(serde=serde)
        self.engine = engine

    async def setup(self) -> None:
        """Create checkpoint tables without changing application tables."""
        async with self.engine.begin() as conn:
            await conn.execute(
                text(
                    """
                    CREATE TABLE IF NOT EXISTS langgraph_checkpoints (
                        thread_id VARCHAR(191) NOT NULL,
                        checkpoint_ns VARCHAR(191) NOT NULL DEFAULT '',
                        checkpoint_id VARCHAR(191) NOT NULL,
                        parent_checkpoint_id VARCHAR(191) NULL,
                        checkpoint_type VARCHAR(128) NOT NULL,
                        checkpoint_blob LONGBLOB NOT NULL,
                        metadata_type VARCHAR(128) NOT NULL,
                        metadata_blob LONGBLOB NOT NULL,
                        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        PRIMARY KEY (thread_id, checkpoint_ns, checkpoint_id),
                        INDEX idx_lg_checkpoints_thread (thread_id, checkpoint_ns, checkpoint_id)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                    """
                )
            )
            await conn.execute(
                text(
                    """
                    CREATE TABLE IF NOT EXISTS langgraph_checkpoint_writes (
                        thread_id VARCHAR(191) NOT NULL,
                        checkpoint_ns VARCHAR(191) NOT NULL DEFAULT '',
                        checkpoint_id VARCHAR(191) NOT NULL,
                        task_id VARCHAR(191) NOT NULL,
                        task_path VARCHAR(512) NOT NULL DEFAULT '',
                        idx INTEGER NOT NULL,
                        channel VARCHAR(191) NOT NULL,
                        value_type VARCHAR(128) NOT NULL,
                        value_blob LONGBLOB NOT NULL,
                        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        PRIMARY KEY (thread_id, checkpoint_ns, checkpoint_id, task_id, idx),
                        INDEX idx_lg_writes_thread (thread_id, checkpoint_ns, checkpoint_id)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                    """
                )
            )

    async def _load_tuple(self, conn: AsyncConnection, row: Any) -> CheckpointTuple:
        mapping = row._mapping if hasattr(row, "_mapping") else row
        checkpoint = self.serde.loads_typed(
            (mapping["checkpoint_type"], bytes(mapping["checkpoint_blob"])),
        )
        metadata = self.serde.loads_typed(
            (mapping["metadata_type"], bytes(mapping["metadata_blob"])),
        )
        writes_result = await conn.execute(
            text(
                """
                SELECT task_id, channel, value_type, value_blob
                FROM langgraph_checkpoint_writes
                WHERE thread_id = :thread_id
                  AND checkpoint_ns = :checkpoint_ns
                  AND checkpoint_id = :checkpoint_id
                ORDER BY task_path, task_id, idx
                """
            ),
            {
                "thread_id": mapping["thread_id"],
                "checkpoint_ns": mapping["checkpoint_ns"],
                "checkpoint_id": mapping["checkpoint_id"],
            },
        )
        pending_writes = [
            (
                write._mapping["task_id"],
                write._mapping["channel"],
                self.serde.loads_typed(
                    (write._mapping["value_type"], bytes(write._mapping["value_blob"]))
                ),
            )
            for write in writes_result
        ]

        config: RunnableConfig = {
            "configurable": {
                "thread_id": mapping["thread_id"],
                "checkpoint_ns": mapping["checkpoint_ns"],
                "checkpoint_id": mapping["checkpoint_id"],
            }
        }
        parent_id = mapping["parent_checkpoint_id"]
        parent_config = None
        if parent_id:
            parent_config = {
                "configurable": {
                    "thread_id": mapping["thread_id"],
                    "checkpoint_ns": mapping["checkpoint_ns"],
                    "checkpoint_id": parent_id,
                }
            }
        return CheckpointTuple(
            config=config,
            checkpoint=checkpoint,
            metadata=metadata,
            parent_config=parent_config,
            pending_writes=pending_writes or None,
        )

    @staticmethod
    def _config_values(config: RunnableConfig) -> tuple[str, str, str | None]:
        configurable = config.get("configurable", {})
        return (
            str(configurable["thread_id"]),
            str(configurable.get("checkpoint_ns") or ""),
            get_checkpoint_id(config),
        )

    async def aget_tuple(self, config: RunnableConfig) -> CheckpointTuple | None:
        thread_id, checkpoint_ns, checkpoint_id = self._config_values(config)
        if checkpoint_id:
            where = "AND checkpoint_id = :checkpoint_id"
            params = {
                "thread_id": thread_id,
                "checkpoint_ns": checkpoint_ns,
                "checkpoint_id": checkpoint_id,
            }
        else:
            where = ""
            params = {"thread_id": thread_id, "checkpoint_ns": checkpoint_ns}

        async with self.engine.connect() as conn:
            result = await conn.execute(
                text(
                    f"""
                    SELECT thread_id, checkpoint_ns, checkpoint_id,
                           parent_checkpoint_id, checkpoint_type, checkpoint_blob,
                           metadata_type, metadata_blob
                    FROM langgraph_checkpoints
                    WHERE thread_id = :thread_id
                      AND checkpoint_ns = :checkpoint_ns
                      {where}
                    ORDER BY checkpoint_id DESC
                    LIMIT 1
                    """
                ),
                params,
            )
            row = result.first()
            return await self._load_tuple(conn, row) if row is not None else None

    async def alist(
        self,
        config: RunnableConfig | None,
        *,
        filter: dict[str, Any] | None = None,
        before: RunnableConfig | None = None,
        limit: int | None = None,
    ) -> AsyncIterator[CheckpointTuple]:
        params: dict[str, Any] = {}
        conditions: list[str] = []
        if config:
            thread_id, checkpoint_ns, checkpoint_id = self._config_values(config)
            conditions.extend(["thread_id = :thread_id", "checkpoint_ns = :checkpoint_ns"])
            params.update(thread_id=thread_id, checkpoint_ns=checkpoint_ns)
            if checkpoint_id:
                conditions.append("checkpoint_id = :checkpoint_id")
                params["checkpoint_id"] = checkpoint_id
        if before is not None:
            before_id = get_checkpoint_id(before)
            if before_id:
                conditions.append("checkpoint_id < :before_id")
                params["before_id"] = before_id
        where = " WHERE " + " AND ".join(conditions) if conditions else ""
        query = (
            "SELECT thread_id, checkpoint_ns, checkpoint_id, parent_checkpoint_id, "
            "checkpoint_type, checkpoint_blob, metadata_type, metadata_blob "
            f"FROM langgraph_checkpoints{where} ORDER BY checkpoint_id DESC"
        )
        if limit is not None:
            query += " LIMIT :limit"
            params["limit"] = int(limit)

        async with self.engine.connect() as conn:
            result = await conn.execute(text(query), params)
            for row in result:
                value = await self._load_tuple(conn, row)
                if filter and any(value.metadata.get(key) != expected for key, expected in filter.items()):
                    continue
                yield value

    async def aput(
        self,
        config: RunnableConfig,
        checkpoint: Checkpoint,
        metadata: CheckpointMetadata,
        new_versions: ChannelVersions,
    ) -> RunnableConfig:
        thread_id, checkpoint_ns, _ = self._config_values(config)
        parent_id = config.get("configurable", {}).get("checkpoint_id")
        checkpoint_type, checkpoint_blob = self.serde.dumps_typed(checkpoint)
        metadata_type, metadata_blob = self.serde.dumps_typed(
            get_serializable_checkpoint_metadata(config, metadata)
        )
        params = {
            "thread_id": thread_id,
            "checkpoint_ns": checkpoint_ns,
            "checkpoint_id": checkpoint["id"],
            "parent_checkpoint_id": parent_id,
            "checkpoint_type": checkpoint_type,
            "checkpoint_blob": checkpoint_blob,
            "metadata_type": metadata_type,
            "metadata_blob": metadata_blob,
        }
        async with self.engine.begin() as conn:
            await conn.execute(
                text(
                    """
                    INSERT INTO langgraph_checkpoints
                        (thread_id, checkpoint_ns, checkpoint_id, parent_checkpoint_id,
                         checkpoint_type, checkpoint_blob, metadata_type, metadata_blob)
                    VALUES
                        (:thread_id, :checkpoint_ns, :checkpoint_id, :parent_checkpoint_id,
                         :checkpoint_type, :checkpoint_blob, :metadata_type, :metadata_blob)
                    ON DUPLICATE KEY UPDATE
                        parent_checkpoint_id = VALUES(parent_checkpoint_id),
                        checkpoint_type = VALUES(checkpoint_type),
                        checkpoint_blob = VALUES(checkpoint_blob),
                        metadata_type = VALUES(metadata_type),
                        metadata_blob = VALUES(metadata_blob)
                    """
                ),
                params,
            )
        return {
            "configurable": {
                "thread_id": thread_id,
                "checkpoint_ns": checkpoint_ns,
                "checkpoint_id": checkpoint["id"],
            }
        }

    async def aput_writes(
        self,
        config: RunnableConfig,
        writes: Sequence[tuple[str, Any]],
        task_id: str,
        task_path: str = "",
    ) -> None:
        thread_id, checkpoint_ns, checkpoint_id = self._config_values(config)
        if not checkpoint_id:
            raise ValueError("checkpoint_id is required when storing checkpoint writes")
        params_list = []
        for idx, (channel, value) in enumerate(writes):
            value_type, value_blob = self.serde.dumps_typed(value)
            params_list.append(
                {
                    "thread_id": thread_id,
                    "checkpoint_ns": checkpoint_ns,
                    "checkpoint_id": checkpoint_id,
                    "task_id": task_id,
                    "task_path": task_path or "",
                    "idx": WRITES_IDX_MAP.get(channel, idx),
                    "channel": channel,
                    "value_type": value_type,
                    "value_blob": value_blob,
                }
            )
        if not params_list:
            return
        async with self.engine.begin() as conn:
            for params in params_list:
                await conn.execute(
                    text(
                        """
                        INSERT INTO langgraph_checkpoint_writes
                            (thread_id, checkpoint_ns, checkpoint_id, task_id, task_path,
                             idx, channel, value_type, value_blob)
                        VALUES
                            (:thread_id, :checkpoint_ns, :checkpoint_id, :task_id, :task_path,
                             :idx, :channel, :value_type, :value_blob)
                        ON DUPLICATE KEY UPDATE
                            task_path = VALUES(task_path),
                            channel = VALUES(channel),
                            value_type = VALUES(value_type),
                            value_blob = VALUES(value_blob)
                        """
                    ),
                    params,
                )

    async def adelete_thread(self, thread_id: str) -> None:
        async with self.engine.begin() as conn:
            await conn.execute(
                text("DELETE FROM langgraph_checkpoint_writes WHERE thread_id = :thread_id"),
                {"thread_id": str(thread_id)},
            )
            await conn.execute(
                text("DELETE FROM langgraph_checkpoints WHERE thread_id = :thread_id"),
                {"thread_id": str(thread_id)},
            )

    async def adelete_for_runs(self, run_ids: Sequence[str]) -> None:
        run_set = {str(run_id) for run_id in run_ids}
        if not run_set:
            return
        async with self.engine.connect() as conn:
            result = await conn.execute(
                text(
                    "SELECT thread_id, checkpoint_id, metadata_type, metadata_blob "
                    "FROM langgraph_checkpoints"
                )
            )
            rows = [row for row in result if self.serde.loads_typed((row._mapping["metadata_type"], bytes(row._mapping["metadata_blob"]))).get("run_id") in run_set]
        for row in rows:
            await self._delete_checkpoint(row._mapping["thread_id"], row._mapping["checkpoint_id"])

    async def _delete_checkpoint(self, thread_id: str, checkpoint_id: str) -> None:
        async with self.engine.begin() as conn:
            await conn.execute(
                text(
                    "DELETE FROM langgraph_checkpoint_writes "
                    "WHERE thread_id = :thread_id AND checkpoint_id = :checkpoint_id"
                ),
                {"thread_id": thread_id, "checkpoint_id": checkpoint_id},
            )
            await conn.execute(
                text(
                    "DELETE FROM langgraph_checkpoints "
                    "WHERE thread_id = :thread_id AND checkpoint_id = :checkpoint_id"
                ),
                {"thread_id": thread_id, "checkpoint_id": checkpoint_id},
            )

    async def acopy_thread(self, source_thread_id: str, target_thread_id: str) -> None:
        async with self.engine.connect() as conn:
            result = await conn.execute(
                text(
                    "SELECT thread_id, checkpoint_ns, checkpoint_id, parent_checkpoint_id, "
                    "checkpoint_type, checkpoint_blob, metadata_type, metadata_blob "
                    "FROM langgraph_checkpoints WHERE thread_id = :thread_id ORDER BY checkpoint_id"
                ),
                {"thread_id": source_thread_id},
            )
            checkpoints = [dict(row._mapping) for row in result]
            writes_result = await conn.execute(
                text(
                    "SELECT checkpoint_ns, checkpoint_id, task_id, task_path, idx, channel, "
                    "value_type, value_blob FROM langgraph_checkpoint_writes WHERE thread_id = :thread_id"
                ),
                {"thread_id": source_thread_id},
            )
            writes = [dict(row._mapping) for row in writes_result]
        async with self.engine.begin() as conn:
            for row in checkpoints:
                row["thread_id"] = target_thread_id
                await conn.execute(
                    text(
                        "INSERT INTO langgraph_checkpoints "
                        "(thread_id, checkpoint_ns, checkpoint_id, parent_checkpoint_id, checkpoint_type, checkpoint_blob, metadata_type, metadata_blob) "
                        "VALUES (:thread_id, :checkpoint_ns, :checkpoint_id, :parent_checkpoint_id, :checkpoint_type, :checkpoint_blob, :metadata_type, :metadata_blob)"
                    ),
                    row,
                )
            for row in writes:
                row["thread_id"] = target_thread_id
                await conn.execute(
                    text(
                        "INSERT INTO langgraph_checkpoint_writes "
                        "(thread_id, checkpoint_ns, checkpoint_id, task_id, task_path, idx, channel, value_type, value_blob) "
                        "VALUES (:thread_id, :checkpoint_ns, :checkpoint_id, :task_id, :task_path, :idx, :channel, :value_type, :value_blob)"
                    ),
                    row,
                )

    async def aprune(self, thread_ids: Sequence[str], *, strategy: str = "keep_latest") -> None:
        if strategy == "delete":
            for thread_id in thread_ids:
                await self.adelete_thread(thread_id)
            return
        if strategy != "keep_latest":
            raise ValueError(f"Unsupported MySQL checkpoint prune strategy: {strategy}")
        for thread_id in thread_ids:
            async with self.engine.connect() as conn:
                result = await conn.execute(
                    text(
                        "SELECT checkpoint_ns, checkpoint_id FROM langgraph_checkpoints "
                        "WHERE thread_id = :thread_id ORDER BY checkpoint_ns, checkpoint_id DESC"
                    ),
                    {"thread_id": str(thread_id)},
                )
                rows = list(result)
            seen: set[str] = set()
            for row in rows:
                ns = row._mapping["checkpoint_ns"]
                if ns not in seen:
                    seen.add(ns)
                    continue
                await self._delete_checkpoint(str(thread_id), row._mapping["checkpoint_id"])

    async def aclose(self) -> None:
        """Release saver-owned resources; the manager owns the engine."""


__all__ = ["AsyncMySQLSaver"]
