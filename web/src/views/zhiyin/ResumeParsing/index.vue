<template>
  <div class="resume-parsing">
    <ResumeBatchWorkflow
      v-if="canRenderBatchWorkflow"
      @workflow-active="batchWorkflowActive = $event"
    />
    <template v-else>
    <!-- ================================================================ -->
    <!-- 阶段1：上传简历视图 -->
    <!-- ================================================================ -->
    <template v-if="step === 1">
      <div class="rp-card">
        <div class="rp-upload-wrap">
          <el-upload ref="uploadRef" v-model:file-list="fileList" drag :limit="1" :accept="acceptTypes" :auto-upload="false" :on-exceed="handleExceed" :before-upload="beforeUpload" list-type="text" class="rp-upload-el">
            <div class="rp-upload-inner">
              <div class="rp-upload-icon">
                <svg width="44" height="44" viewBox="0 0 44 44" fill="none">
                  <path d="M22 2V30M22 2L13 11M22 2L31 11" stroke="#F2A23C" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
                  <path d="M6 26V36C6 38.2 7.8 40 10 40H34C36.2 40 38 38.2 38 36V26" stroke="#D0D5DD" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
              </div>
              <div class="rp-upload-title">点击或拖拽文件到此处上传</div>
              <div class="rp-upload-hint">支持 pdf、doc、docx、txt 格式，单个文件不超过 20MB</div>
              <el-button class="rp-btn-orange" size="default" @click="selectSingleFile">选择文件</el-button>
              <div class="rp-upload-or">或</div>
              <el-button class="rp-btn-outline" size="default" @click="selectFolder">选择文件夹</el-button>
              <div class="rp-upload-batch">支持上传简历文件</div>
            </div>
          </el-upload>
        </div>
      </div>

      <!-- 底部操作按钮 -->
      <div class="rp-action-bar">
        <el-button class="rp-btn-orange rp-btn-parse" :disabled="fileList.length === 0" @click="startParsing">开始解析</el-button>
      </div>
    </template>

    <!-- ================================================================ -->
    <!-- 阶段2：解析进度视图 -->
    <!-- ================================================================ -->
    <template v-if="step === 2">
      <div class="rp-card">
        <h3 class="rp-card-title">解析进度</h3>
        <div class="rp-progress-tl">
          <div v-for="(sub, idx) in subSteps" :key="idx" class="rp-tl-item" :class="sub.status">
            <div class="rp-tl-icon">
              <svg v-if="sub.status === 'processing'" class="rp-spin" width="20" height="20" viewBox="0 0 20 20" fill="none">
                <circle cx="10" cy="10" r="8" stroke="#F2A23C" stroke-width="2" stroke-dasharray="40 10" stroke-linecap="round"/>
              </svg>
              <svg v-else-if="sub.status === 'done'" width="20" height="20" viewBox="0 0 20 20" fill="none">
                <circle cx="10" cy="10" r="10" fill="#67C23A"/><path d="M6 10L9 13L14 7" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
              <svg v-else width="20" height="20" viewBox="0 0 20 20" fill="none">
                <circle cx="10" cy="10" r="8" stroke="#D0D5DD" stroke-width="2"/>
              </svg>
            </div>
            <div class="rp-tl-info">
              <div class="rp-tl-title">{{ sub.title }}</div>
              <div class="rp-tl-desc">{{ sub.desc }}</div>
            </div>
            <span class="rp-tl-tag" :class="tagClass(sub.status)">{{ tagText(sub.status) }}</span>
          </div>
        </div>
      </div>
    </template>

    <!-- ================================================================ -->
    <!-- 阶段3：批量模式 → 已解析列表 -->
    <!-- ================================================================ -->
    <template v-if="step === 3 && uploadMode === 'batch'">
      <div class="rp-detail-notice">
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none"><circle cx="9" cy="9" r="9" fill="#67C23A"/><path d="M5 9L7.5 11.5L13 6" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
        <span>批量解析完成！共解析 {{ parsedResumes.length }} 份简历，点击眼睛图标查看详情</span>
      </div>
      <div class="rp-card">
        <div class="rp-batch-toolbar">
          <span class="rp-batch-info">已选 {{ selectedResumes.length }} 份简历</span>
          <el-button class="rp-btn-orange" size="small" :disabled="selectedResumes.length === 0" @click="handleBatchMatch">批量人岗匹配</el-button>
        </div>
        <el-table ref="multipleTableRef" :data="parsedResumes" stripe style="width:100%" size="default" :height="350" @selection-change="onSelectionChange">
          <el-table-column type="selection" width="45" />
          <el-table-column prop="fileName" label="文件名" min-width="210" />
          <el-table-column prop="name" label="姓名" width="75" />
          <el-table-column prop="position" label="应聘岗位" min-width="130" />
          <el-table-column prop="fileSize" label="文件大小" width="85" />
          <el-table-column prop="completeTime" label="解析完成时间" width="155" />
          <el-table-column label="操作" width="140" align="center">
            <template #default="{ row }">
              <el-button type="warning" size="small" link @click="showBatchDetail(row.id)">查看详情</el-button>
              <el-button type="danger" size="small" link @click="handleDelete(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
        <div style="display:flex;justify-content:center;padding-top:14px;">
          <el-pagination background layout="prev, pager, next" :total="parsedResumes.length * 3" :page-size="5" size="small" />
        </div>
      </div>
      <div class="rp-detail-actions">
        <el-button class="rp-btn-outline" size="default" @click="resetUpload">重新上传</el-button>
      </div>

      <!-- 批量预览弹窗 -->
      <el-dialog v-model="previewVisible" title="简历预览" width="760px" destroy-on-close>
        <template v-if="previewResumeId">
          <div class="rp-detail-notice" style="margin-bottom:16px;">
            <svg width="18" height="18" viewBox="0 0 18 18" fill="none"><circle cx="9" cy="9" r="9" fill="#67C23A"/><path d="M5 9L7.5 11.5L13 6" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
            <span>简历解析完成！已为您生成结构化报告</span>
          </div>
          <div v-if="detailData" class="rp-dialog-body">
            <div class="rp-card" style="padding:20px 24px;margin-bottom:14px;">
              <h3 class="rp-card-title" style="margin-bottom:14px;">基本信息</h3>
              <div class="rp-detail-basic">
                <div class="rp-db-left">
                  <div class="rp-db-avatar">{{ resumeInitial }}</div>
                  <div class="rp-db-name">{{ detailData.basicInfo.name }}</div>
                  <div class="rp-db-meta">{{ resumeMeta }}</div>
                </div>
                <div class="rp-db-right">
                  <div class="rp-db-contact">
                    <div class="rp-db-ci"><span class="rp-db-lbl">手机号</span><span>{{ detailData.basicInfo.phone }}</span></div>
                    <div class="rp-db-ci"><span class="rp-db-lbl">邮箱</span><span>{{ detailData.basicInfo.email }}</span></div>
                    <div class="rp-db-ci"><span class="rp-db-lbl">所在地</span><span>{{ detailData.basicInfo.city }}</span></div>
                    <div class="rp-db-ci"><span class="rp-db-lbl">领英链接</span><span>{{ detailData.basicInfo.linkedin || '—' }}</span></div>
                  </div>
                  <div class="rp-db-intent">
                    <div class="rp-db-intent-title">求职意向</div>
                    <div class="rp-db-intent-grid">
                      <div><span class="rp-db-lbl">期望岗位</span><span>{{ detailData.basicInfo.targetPosition }}</span></div>
                      <div><span class="rp-db-lbl">期望行业</span><span>{{ detailData.basicInfo.targetIndustry }}</span></div>
                      <div><span class="rp-db-lbl">期望城市</span><span>{{ detailData.basicInfo.targetCity }}</span></div>
                      <div><span class="rp-db-lbl">期望薪资</span><span>{{ detailData.basicInfo.targetSalary }}</span></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div class="rp-card" style="padding:20px 24px;margin-bottom:14px;">
              <h3 class="rp-card-title" style="margin-bottom:14px;">教育背景</h3>
              <div v-for="(edu, i) in detailData.education" :key="i" class="rp-edu-item">
                <div class="rp-edu-header">
                  <span class="rp-edu-period">{{ edu.period }}</span>
                  <span class="rp-edu-school">{{ edu.school }}</span>
                  <span class="rp-edu-degree">{{ edu.degree }}</span>
                  <span class="rp-edu-major">{{ edu.major }}</span>
                </div>
                <div class="rp-edu-extra">
                  <span v-if="edu.gpa">GPA：{{ edu.gpa }}</span>
                  <span v-if="edu.rank">专业排名：{{ edu.rank }}</span>
                  <span v-if="edu.courses">主修课程：{{ edu.courses }}</span>
                </div>
              </div>
            </div>
            <div class="rp-card" style="padding:20px 24px;margin-bottom:14px;">
              <h3 class="rp-card-title" style="margin-bottom:14px;">工作经历</h3>
              <div v-for="(work, i) in detailData.workExperience" :key="i" class="rp-work-item">
                <div class="rp-work-header">
                  <span class="rp-work-period">{{ work.period }}</span>
                  <span class="rp-work-company">{{ work.company }}</span>
                  <span class="rp-work-pos">{{ work.position }}</span>
                </div>
                <ul class="rp-work-points">
                  <li v-for="(pt, j) in work.points" :key="j">{{ pt }}</li>
                </ul>
              </div>
            </div>
            <div class="rp-card" style="padding:20px 24px;margin-bottom:14px;">
              <h3 class="rp-card-title" style="margin-bottom:14px;">技能标签</h3>
              <div class="rp-skills-row">
                <el-tag v-for="sk in detailData.skills" :key="sk" class="rp-skill-tag">{{ sk }}</el-tag>
              </div>
            </div>
            <div class="rp-card" style="padding:20px 24px;margin-bottom:14px;">
              <h3 class="rp-card-title" style="margin-bottom:14px;">项目经验</h3>
              <div v-for="(proj, i) in detailData.projects" :key="i" class="rp-project-item">
                <div class="rp-proj-header">
                  <span class="rp-proj-name">{{ proj.name }}</span>
                  <span class="rp-proj-role">{{ proj.role }}</span>
                  <span class="rp-proj-time">{{ proj.time }}</span>
                </div>
                <ul class="rp-proj-points">
                  <li v-if="proj.description"><span class="rp-pp-label">项目描述：</span>{{ proj.description }}</li>
                  <li><span class="rp-pp-label">工作职责：</span>{{ proj.responsibilities }}</li>
                  <li><span class="rp-pp-label">项目成果：</span>{{ proj.achievement }}</li>
                </ul>
              </div>
            </div>
            <div class="rp-card" style="padding:20px 24px;">
              <h3 class="rp-card-title" style="margin-bottom:14px;">自我评价</h3>
              <p class="rp-self-text">{{ detailData.selfEvaluation }}</p>
            </div>
          </div>
        </template>
        <template #footer>
          <div class="rp-dialog-footer">
            <div class="rp-dialog-footer-left">
              <el-button class="rp-btn-outline" size="default" @click="resetUpload">重新上传</el-button>
              <el-button class="rp-btn-outline" size="default">修改</el-button>
              <el-button class="rp-btn-orange" size="default" @click="previewVisible = false">确认</el-button>
            </div>
          </div>
        </template>
      </el-dialog>
    </template>

    <!-- ================================================================ -->
    <!-- 阶段3：单文件模式 → 简历结构化详情页面 -->
    <!-- ================================================================ -->
    <template v-if="step === 3 && uploadMode === 'single' && detailData">
      <div class="rp-detail-notice">
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none"><circle cx="9" cy="9" r="9" fill="#67C23A"/><path d="M5 9L7.5 11.5L13 6" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
        <span v-if="!isEditing">简历解析完成！已为您生成结构化报告，点击「修改」可编辑，确认后保存到数据库</span>
        <span v-else>编辑模式下可直接修改各字段，完成后点击「确认」保存</span>
      </div>

      <!-- 只读展示 -->
      <template v-if="!isEditing">
      <!-- ①基本信息 -->
      <div class="rp-card">
        <h3 class="rp-card-title">基本信息</h3>
        <div class="rp-detail-basic">
          <div class="rp-db-left">
            <div class="rp-db-avatar">{{ resumeInitial }}</div>
            <div class="rp-db-name">{{ detailData.basicInfo.name }}</div>
            <div class="rp-db-meta">{{ resumeMeta }}</div>
          </div>
          <div class="rp-db-right">
            <div class="rp-db-contact">
              <div class="rp-db-ci"><span class="rp-db-lbl">手机号</span><span>{{ detailData.basicInfo.phone }}</span></div>
              <div class="rp-db-ci"><span class="rp-db-lbl">邮箱</span><span>{{ detailData.basicInfo.email }}</span></div>
              <div class="rp-db-ci"><span class="rp-db-lbl">所在地</span><span>{{ detailData.basicInfo.city }}</span></div>
              <div class="rp-db-ci"><span class="rp-db-lbl">领英链接</span><span>{{ detailData.basicInfo.linkedin || '—' }}</span></div>
            </div>
            <div class="rp-db-intent">
              <div class="rp-db-intent-title">求职意向</div>
              <div class="rp-db-intent-grid">
                <div><span class="rp-db-lbl">期望岗位</span><span>{{ detailData.basicInfo.targetPosition }}</span></div>
                <div><span class="rp-db-lbl">期望行业</span><span>{{ detailData.basicInfo.targetIndustry }}</span></div>
                <div><span class="rp-db-lbl">期望城市</span><span>{{ detailData.basicInfo.targetCity }}</span></div>
                <div><span class="rp-db-lbl">期望薪资</span><span>{{ detailData.basicInfo.targetSalary }}</span></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- ②教育背景 -->
      <div class="rp-card">
        <h3 class="rp-card-title">教育背景</h3>
        <div v-for="(edu, i) in detailData.education" :key="i" class="rp-edu-item">
          <div class="rp-edu-header">
            <span class="rp-edu-period">{{ edu.period }}</span>
            <span class="rp-edu-school">{{ edu.school }}</span>
            <span class="rp-edu-degree">{{ edu.degree }}</span>
            <span class="rp-edu-major">{{ edu.major }}</span>
          </div>
          <div class="rp-edu-extra">
            <span v-if="edu.gpa">GPA：{{ edu.gpa }}</span>
            <span v-if="edu.rank">专业排名：{{ edu.rank }}</span>
            <span v-if="edu.courses">主修课程：{{ edu.courses }}</span>
          </div>
        </div>
      </div>

      <!-- ③工作经历 -->
      <div class="rp-card">
        <h3 class="rp-card-title">工作经历</h3>
        <div v-for="(work, i) in detailData.workExperience" :key="i" class="rp-work-item">
          <div class="rp-work-header">
            <span class="rp-work-period">{{ work.period }}</span>
            <span class="rp-work-company">{{ work.company }}</span>
            <span class="rp-work-pos">{{ work.position }}</span>
          </div>
          <ul class="rp-work-points">
            <li v-for="(pt, j) in work.points" :key="j">{{ pt }}</li>
          </ul>
        </div>
      </div>

      <!-- ④技能标签 -->
      <div class="rp-card">
        <h3 class="rp-card-title">技能标签</h3>
        <div class="rp-skills-row">
          <el-tag v-for="sk in detailData.skills" :key="sk" class="rp-skill-tag">{{ sk }}</el-tag>
        </div>
      </div>

      <!-- ⑤项目经验 -->
      <div class="rp-card">
        <h3 class="rp-card-title">项目经验</h3>
        <div v-for="(proj, i) in detailData.projects" :key="i" class="rp-project-item">
          <div class="rp-proj-header">
            <span class="rp-proj-name">{{ proj.name }}</span>
            <span class="rp-proj-role">{{ proj.role }}</span>
            <span class="rp-proj-time">{{ proj.time }}</span>
          </div>
          <ul class="rp-proj-points">
            <li v-if="proj.description"><span class="rp-pp-label">项目描述：</span>{{ proj.description }}</li>
            <li><span class="rp-pp-label">工作职责：</span>{{ proj.responsibilities }}</li>
            <li><span class="rp-pp-label">项目成果：</span>{{ proj.achievement }}</li>
          </ul>
        </div>
      </div>

      <!-- ⑥自我评价 -->
      <div class="rp-card">
        <h3 class="rp-card-title">自我评价</h3>
        <p class="rp-self-text">{{ detailData.selfEvaluation }}</p>
      </div>
      </template>

      <!-- 可编辑表单 -->
      <template v-else>
        <!-- ①基本信息 -->
        <div class="rp-card">
          <h3 class="rp-card-title">基本信息</h3>
          <div class="rp-edit-grid">
            <div class="rp-edit-field"><label>姓名</label><el-input v-model="editingData.basicInfo.name" placeholder="姓名" /></div>
            <div class="rp-edit-field"><label>性别</label><el-input v-model="editingData.basicInfo.gender" placeholder="性别" /></div>
            <div class="rp-edit-field"><label>年龄</label><el-input v-model="editingData.basicInfo.age" placeholder="年龄" /></div>
            <div class="rp-edit-field"><label>手机号</label><el-input v-model="editingData.basicInfo.phone" placeholder="手机号" /></div>
            <div class="rp-edit-field"><label>邮箱</label><el-input v-model="editingData.basicInfo.email" placeholder="邮箱" /></div>
            <div class="rp-edit-field"><label>所在地</label><el-input v-model="editingData.basicInfo.city" placeholder="所在地" /></div>
            <div class="rp-edit-field"><label>期望岗位</label><el-input v-model="editingData.basicInfo.targetPosition" placeholder="期望岗位" /></div>
            <div class="rp-edit-field"><label>期望行业</label><el-input v-model="editingData.basicInfo.targetIndustry" placeholder="期望行业" /></div>
            <div class="rp-edit-field"><label>期望城市</label><el-input v-model="editingData.basicInfo.targetCity" placeholder="期望城市" /></div>
            <div class="rp-edit-field"><label>期望薪资</label><el-input v-model="editingData.basicInfo.targetSalary" placeholder="期望薪资" /></div>
          </div>
        </div>

        <!-- ②教育背景 -->
        <div class="rp-card">
          <div class="rp-edit-block-header">
            <h3 class="rp-card-title" style="margin:0;">教育背景</h3>
            <el-button class="rp-btn-outline" size="small" @click="addEducation">+ 添加</el-button>
          </div>
          <div v-for="(edu, i) in editingData.education" :key="i" class="rp-edit-block">
            <div class="rp-edit-grid">
              <div class="rp-edit-field"><label>时间</label><el-input v-model="edu.period" placeholder="如 2016.09 - 2020.06" /></div>
              <div class="rp-edit-field"><label>学校</label><el-input v-model="edu.school" /></div>
              <div class="rp-edit-field"><label>学历</label><el-input v-model="edu.degree" /></div>
              <div class="rp-edit-field"><label>专业</label><el-input v-model="edu.major" /></div>
              <div class="rp-edit-field"><label>GPA</label><el-input v-model="edu.gpa" /></div>
            </div>
            <el-button class="rp-edit-del" size="small" type="danger" link @click="removeEducation(i)">删除</el-button>
          </div>
          <div v-if="editingData.education.length === 0" class="rp-empty">暂未添加教育背景</div>
        </div>

        <!-- ③工作经历 -->
        <div class="rp-card">
          <div class="rp-edit-block-header">
            <h3 class="rp-card-title" style="margin:0;">工作经历</h3>
            <el-button class="rp-btn-outline" size="small" @click="addWork">+ 添加</el-button>
          </div>
          <div v-for="(work, i) in editingData.workExperience" :key="i" class="rp-edit-block">
            <div class="rp-edit-grid">
              <div class="rp-edit-field"><label>时间</label><el-input v-model="work.period" placeholder="如 2022.03 - 至今" /></div>
              <div class="rp-edit-field"><label>公司</label><el-input v-model="work.company" /></div>
              <div class="rp-edit-field"><label>职位</label><el-input v-model="work.position" /></div>
            </div>
            <div class="rp-edit-field" style="margin-top:10px;">
              <label>工作描述</label>
              <el-input v-model="work.pointsText" type="textarea" :rows="3" placeholder="每行一条，用换行分隔" />
            </div>
            <el-button class="rp-edit-del" size="small" type="danger" link @click="removeWork(i)">删除</el-button>
          </div>
          <div v-if="editingData.workExperience.length === 0" class="rp-empty">暂未添加工作经历</div>
        </div>

        <!-- ④技能标签 -->
        <div class="rp-card">
          <div class="rp-edit-block-header">
            <h3 class="rp-card-title" style="margin:0;">技能标签</h3>
          </div>
          <div class="rp-skills-row" style="margin-bottom:10px;">
            <el-tag v-for="(sk, i) in editingData.skills" :key="i" class="rp-skill-tag" closable @close="removeSkill(i)">{{ sk }}</el-tag>
          </div>
          <div style="display:flex;gap:8px;align-items:center;">
            <el-input v-model="newSkill" placeholder="输入技能名，回车添加" style="max-width:280px;" @keyup.enter="addSkill" />
            <el-button class="rp-btn-orange" size="default" @click="addSkill">添加</el-button>
          </div>
        </div>

        <!-- ⑤项目经验 -->
        <div class="rp-card">
          <div class="rp-edit-block-header">
            <h3 class="rp-card-title" style="margin:0;">项目经验</h3>
            <el-button class="rp-btn-outline" size="small" @click="addProject">+ 添加</el-button>
          </div>
          <div v-for="(proj, i) in editingData.projects" :key="i" class="rp-edit-block">
            <div class="rp-edit-grid">
              <div class="rp-edit-field"><label>项目名</label><el-input v-model="proj.name" /></div>
              <div class="rp-edit-field"><label>角色</label><el-input v-model="proj.role" /></div>
              <div class="rp-edit-field"><label>时间</label><el-input v-model="proj.time" /></div>
            </div>
            <div class="rp-edit-field" style="margin-top:10px;"><label>项目描述</label><el-input v-model="proj.description" type="textarea" :rows="2" /></div>
            <div class="rp-edit-field" style="margin-top:10px;"><label>工作职责</label><el-input v-model="proj.responsibilities" type="textarea" :rows="2" /></div>
            <div class="rp-edit-field" style="margin-top:10px;"><label>项目成果</label><el-input v-model="proj.achievement" type="textarea" :rows="2" /></div>
            <el-button class="rp-edit-del" size="small" type="danger" link @click="removeProject(i)">删除</el-button>
          </div>
          <div v-if="editingData.projects.length === 0" class="rp-empty">暂未添加项目经验</div>
        </div>

        <!-- ⑥自我评价 -->
        <div class="rp-card">
          <h3 class="rp-card-title">自我评价</h3>
          <el-input v-model="editingData.selfEvaluation" type="textarea" :rows="4" placeholder="自我评价" />
        </div>
      </template>

      <!-- 底部操作按钮 -->
      <div class="rp-detail-actions">
        <el-button class="rp-btn-outline" size="default" @click="resetUpload">重新上传</el-button>
        <el-button v-if="isEditing" class="rp-btn-outline" size="default" @click="cancelEdit">取消</el-button>
        <el-button v-else class="rp-btn-outline" size="default" @click="initEditingData">修改</el-button>
        <el-button class="rp-btn-orange" size="default" @click="handleConfirmSave">确认</el-button>
      </div>
    </template>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { resumeApi } from '@/apis/resume_api'
import { useAppStore } from '@/stores/zhiyin'
import { useUserStore } from '@/stores/user'
import ResumeBatchWorkflow from './ResumeBatchWorkflow.vue'

defineOptions({ name: 'ResumeParsing' })

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()
const userStore = useUserStore()
const batchWorkflowActive = ref(false)
const canRenderBatchWorkflow = computed(() => (
  (userStore.isLoggedIn && userStore.viewRole === 'hr')
  || batchWorkflowActive.value
  || Boolean(route.query.batchId)
))

const step = ref(1)
const uploadMode = ref('single')
const acceptTypes = '.pdf,.doc,.docx,.txt'
const uploadRef = ref(null)
const fileList = ref([])
const parsedResumes = ref([])
const previewVisible = ref(false)
const previewResumeId = ref(null)
const multipleTableRef = ref(null)
const selectedResumes = ref([])

// === 编辑与保存 ===
const isEditing = ref(false)
const currentTaskId = ref('')
const newSkill = ref('')
const editingData = reactive({
  id: '',
  basicInfo: {},
  skills: [],
  education: [],
  workExperience: [],
  projects: [],
  selfEvaluation: ''
})

function onSelectionChange(rows) { selectedResumes.value = rows }

function handleDelete(row) {
  parsedResumes.value = parsedResumes.value.filter(r => r.id !== row.id)
  ElMessage.success('已删除简历：' + row.name)
}

function handleBatchMatch() {
  if (selectedResumes.value.length === 0) {
    ElMessage.warning('请至少选择一份简历')
    return
  }
  const names = selectedResumes.value.map(r => r.name).join('、')
  ElMessage.success('已携带 ' + selectedResumes.value.length + ' 份简历（' + names + '）进入人岗匹配')
  router.push('/zhiyin/job-matching')
}

const subSteps = reactive([
  { title: '智能提取中', desc: '正在提取简历中的关键信息...', status: 'processing' },
  { title: '结构化分析中', desc: '正在对提取的信息进行结构化分析...', status: 'waiting' },
  { title: '生成报告中', desc: '正在生成简历解析报告...', status: 'waiting' }
])

const detailData = computed(() => {
  if (previewResumeId.value) {
    return appStore.resumeCache
  }
  if (step.value === 3 && uploadMode.value === 'single') {
    return appStore.resumeCache
  }
  return null
})

const resumeInitial = computed(() => detailData.value?.basicInfo?.name?.slice(0, 1) || '')
const resumeMeta = computed(() => {
  const age = detailData.value?.basicInfo?.age
  const degree = detailData.value?.education?.[0]?.degree
  return [age ? `${age}岁` : '', degree || ''].filter(Boolean).join(' · ')
})

// === 编辑与保存 ===
function clone(src) { return JSON.parse(JSON.stringify(src)) }

function initEditingData() {
  const src = appStore.resumeCache
  if (!src) { ElMessage.warning('暂无简历数据'); return }
  const data = clone(src)
  data.basicInfo = { ...{ name: '', gender: '', age: '', phone: '', email: '', city: '', address: '', targetPosition: '', targetIndustry: '', targetCity: '', targetSalary: '', linkedin: '' }, ...(data.basicInfo || {}) }
  data.skills = Array.isArray(data.skills) ? data.skills : []
  data.education = Array.isArray(data.education) ? data.education : []
  data.workExperience = Array.isArray(data.workExperience) ? data.workExperience : []
  data.projects = Array.isArray(data.projects) ? data.projects : []
  data.selfEvaluation = data.selfEvaluation || ''
  data.workExperience.forEach(w => { w.pointsText = Array.isArray(w.points) ? w.points.join('\n') : (w.pointsText || '') })
  Object.assign(editingData, data)
  isEditing.value = true
}

function cancelEdit() {
  isEditing.value = false
  newSkill.value = ''
}

async function handleConfirmSave() {
  const data = clone(editingData)
  data.workExperience.forEach(w => { w.points = String(w.pointsText || '').split('\n').map(s => s.trim()).filter(Boolean) })
  try {
    const res = await resumeApi.saveResumeRecord({
      taskId: currentTaskId.value,
      basicInfo: data.basicInfo,
      fullData: data
    })
    const record = res?.record || {}
    appStore.setResumeCache(data)
    appStore.setResumeRecord(record.resumeId)
    isEditing.value = false
    newSkill.value = ''
    ElMessage.success('简历已保存')
  } catch (err) {
    ElMessage.error(err.message || '保存失败')
  }
}

function addEducation() { editingData.education.push({ period: '', school: '', degree: '', major: '', gpa: '', courses: '', rank: '' }) }
function removeEducation(i) { editingData.education.splice(i, 1) }
function addWork() { editingData.workExperience.push({ period: '', company: '', position: '', points: [], pointsText: '' }) }
function removeWork(i) { editingData.workExperience.splice(i, 1) }
function addProject() { editingData.projects.push({ name: '', role: '', time: '', description: '', responsibilities: '', achievement: '' }) }
function removeProject(i) { editingData.projects.splice(i, 1) }
function removeSkill(i) { editingData.skills.splice(i, 1) }
function addSkill() {
  const s = String(newSkill.value || '').trim()
  if (!s) return
  if (editingData.skills.includes(s)) { ElMessage.warning('技能已存在'); return }
  editingData.skills.push(s)
  newSkill.value = ''
}

function tagClass(s) { return s === 'processing' ? 'orange' : s === 'done' ? 'green' : 'gray' }
function tagText(s) { return s === 'processing' ? '进行中' : s === 'done' ? '已完成' : '等待中' }

function handleExceed() { ElMessage.warning('仅限上传 1 个文件') }
function beforeUpload(file) {
  if (file.size > 20 * 1024 * 1024) { ElMessage.error('文件大小不能超过 20MB'); return false }
  return true
}

function selectSingleFile() {
  uploadMode.value = 'single'
  // 触发 el-upload 的文件选择
  uploadRef.value?.$el.querySelector('input')?.click()
}

function selectFolder() {
  uploadMode.value = 'batch'
  ElMessage.info('批量上传功能开发中，请使用单文件模式')
  fileList.value = []
}

function startParsing() {
  if (fileList.value.length === 0) {
    ElMessage.warning('请先选择文件')
    return
  }

  const file = fileList.value[0].raw || fileList.value[0]
  const formData = new FormData()
  formData.append('file', file)

  step.value = 2
  subSteps[0].status = 'processing'; subSteps[1].status = 'waiting'; subSteps[2].status = 'waiting'

  resumeApi.analyzeResume(formData, null, ['basic_info', 'work_experience', 'education', 'projects', 'self_evaluation', 'skills', 'certifications', 'languages'])
    .then(async (res) => {
      const taskId = res.task_id
      currentTaskId.value = taskId
      ElMessage.success('简历解析任务已提交')

      try {
        const result = await resumeApi.pollResumeTask(
          taskId,
          (progress) => {
            if (progress >= 15 && progress < 50) {
              subSteps[0].status = 'done'; subSteps[1].status = 'processing'; subSteps[2].status = 'waiting'
            } else if (progress >= 50 && progress < 85) {
              subSteps[1].status = 'done'; subSteps[2].status = 'processing'
            } else if (progress >= 85) {
              subSteps[2].status = 'done'
            }
          },
          2000,
          300000
        )

        // 将后端返回格式转换为前端展示格式
        const frontendData = transformBackendData(result)
        appStore.setResumeCache(frontendData)

        if (uploadMode.value === 'batch') {
          parsedResumes.value = [{
            id: 1,
            fileName: file.name || '简历.pdf',
            name: frontendData.basicInfo?.name || '',
            position: frontendData.basicInfo?.targetPosition || '',
            fileSize: file.size ? `${Math.ceil(file.size / 1024)} KB` : '',
            completeTime: new Date().toLocaleString('zh-CN')
          }]
          step.value = 3
        } else {
          step.value = 3
        }
      } catch (err) {
        ElMessage.error(err.message || '简历解析失败')
        step.value = 1
        subSteps.forEach(s => s.status = 'waiting')
      }
    })
    .catch((err) => {
      ElMessage.error(err.message || '提交失败')
      step.value = 1
      subSteps.forEach(s => s.status = 'waiting')
    })
}

function textValue(value) {
  if (value === null || value === undefined) return ''
  if (Array.isArray(value)) return value.map(textValue).filter(Boolean).join(', ')
  return String(value).trim()
}

function valueOf(source, keys) {
  for (const key of keys) {
    const value = source?.[key]
    if (value !== null && value !== undefined && value !== '') return value
  }
  return ''
}

function asList(value) {
  if (Array.isArray(value)) return value
  return value === null || value === undefined || value === '' ? [] : [value]
}

function formatPeriod(period) {
  if (typeof period === 'string') return period.trim()
  const start = textValue(valueOf(period, ['startDate', 'start_date', 'start']))
  const end = textValue(valueOf(period, ['endDate', 'end_date', 'end']))
  return [start, end].filter(Boolean).join(' - ')
}

function formatDisplayList(value, titleKeys, detailKeys) {
  return asList(value)
    .map((item) => {
      if (typeof item !== 'object' || item === null) return textValue(item)
      const title = textValue(valueOf(item, titleKeys))
      const details = detailKeys.map((key) => textValue(item[key])).filter(Boolean)
      return [title, ...details].filter(Boolean).join(' - ')
    })
    .filter(Boolean)
}

function transformBackendData(backendData) {
  const data = backendData?.result || backendData?.data || backendData || {}
  const basicInfo = data.basicInfo || data.basic_info || data.personalInfo || {}
  const education = asList(data.education || data.educationExperience)
  const workExperience = asList(data.workExperience || data.work_experience)
  const projects = asList(data.projects || data.projectExperience)
  const desiredLocation = asList(valueOf(basicInfo, ['desiredLocation', 'desired_location']))

  return {
    id: textValue(data.resumeId || data.resume_id),
    basicInfo: {
      name: textValue(valueOf(basicInfo, ['name', 'fullName', 'full_name'])),
      gender: textValue(valueOf(basicInfo, ['gender'])),
      age: textValue(valueOf(basicInfo, ['age', 'ageNum'])),
      phone: textValue(valueOf(basicInfo, ['phoneNumber', 'phone', 'mobile'])),
      email: textValue(valueOf(basicInfo, ['personalEmail', 'email'])),
      city: textValue(valueOf(basicInfo, ['currentLocation', 'current_location'])),
      address: textValue(valueOf(basicInfo, ['address', 'currentLocation', 'current_location'])),
      targetPosition: textValue(valueOf(basicInfo, ['targetPosition', 'desiredPosition', 'desired_position'])),
      targetIndustry: textValue(valueOf(basicInfo, ['targetIndustry', 'desiredIndustry', 'desired_industry'])),
      targetCity: textValue(desiredLocation[0]),
      targetSalary: textValue(valueOf(basicInfo, ['targetSalary', 'desiredSalary', 'desired_salary'])),
      linkedin: textValue(valueOf(basicInfo, ['linkedin', 'linkedIn'])),
    },
    skills: formatDisplayList(data.skills || data.skillList, ['name', 'skill', 'title'], ['level']),
    certifications: formatDisplayList(data.certifications || data.certificates, ['name', 'title', 'certificate'], ['issuer', 'date']),
    languages: formatDisplayList(data.languages, ['name', 'language'], ['proficiency', 'level']),
    education: education.map((item) => ({
      period: formatPeriod(item.period || item.educationPeriod),
      school: textValue(valueOf(item, ['school', 'schoolName', 'school_name'])),
      degree: textValue(valueOf(item, ['degreeLevel', 'degree', 'degree_level'])),
      major: textValue(valueOf(item, ['major', 'specialty'])),
      gpa: textValue(valueOf(item, ['gpa'])),
      courses: textValue(valueOf(item, ['educationDescription', 'description'])),
      rank: textValue(valueOf(item, ['rank'])),
    })),
    workExperience: workExperience.map((item) => ({
      period: formatPeriod(item.employmentPeriod || item.period),
      company: textValue(valueOf(item, ['companyName', 'company', 'company_name'])),
      position: textValue(valueOf(item, ['position', 'title'])),
      points: textValue(valueOf(item, ['jobDescription', 'description', 'responsibilities'])).split('\n').filter(Boolean),
    })),
    projects: projects.map((item) => ({
      name: textValue(valueOf(item, ['name', 'projectName', 'project_name'])),
      role: textValue(valueOf(item, ['role', 'position'])),
      time: textValue(valueOf(item, ['time', 'period'])),
      description: textValue(valueOf(item, ['description'])),
      responsibilities: textValue(valueOf(item, ['responsibilities', 'responsibility'])),
      achievement: textValue(valueOf(item, ['achievement', 'achievements'])),
    })),
    selfEvaluation: textValue(valueOf(data, ['selfEvaluation', 'self_evaluation', 'summary'])),
  }
}

function showBatchDetail(id) {
  previewResumeId.value = id
  if (appStore.resumeCache) {
    appStore.setResumeCache(appStore.resumeCache)
  }
  previewVisible.value = true
}

function resetUpload() {
  step.value = 1
  uploadMode.value = 'single'
  fileList.value = []
  parsedResumes.value = []
  previewVisible.value = false
  previewResumeId.value = null
  isEditing.value = false
  currentTaskId.value = ''
  subSteps[0].status = 'processing'; subSteps[1].status = 'waiting'; subSteps[2].status = 'waiting'
}
</script>

<style scoped>
.resume-parsing { max-width: 1200px; margin: 0 auto; padding: 72px 32px 40px; background: #f7f9fc; min-height: calc(100vh - 120px); }

/* ===== 卡片 ===== */
.rp-card { background: #fff; border-radius: 12px; padding: 28px 32px; margin-bottom: 20px; border: 1px solid #F0F0F2; }
.rp-card-title { font-size: 16px; font-weight: 600; color: #1D1D1F; margin: 0 0 18px; }

/* 上传卡片：去掉外层灰色边框，仅保留内部白底 */
.rp-card:has(.rp-upload-wrap) { border: none; margin-bottom: 16px; }

/* ===== 上传区 ===== */
.rp-upload-wrap { width: 100%; }
.rp-upload-el { width: 100%; }
.rp-upload-el :deep(.el-upload-dragger) {
  width: 100%; height: auto; padding: 72px 40px;
  border: 2px dashed #D0D5DD; border-radius: 12px; background: #fff;
  display: flex; justify-content: center;
}
.rp-upload-el :deep(.el-upload-dragger:hover) { border-color: #FFB86C; }
.rp-upload-el :deep(.el-upload-dragger.is-dragover) { border-color: #FFB86C; background: #FFFAF0; }
.rp-upload-inner { display: flex; flex-direction: column; align-items: center; text-align: center; }
.rp-upload-icon { margin-bottom: 14px; }
.rp-upload-title { font-size: 18px; color: #1D1D1F; font-weight: 500; margin-bottom: 8px; }
.rp-upload-hint { font-size: 14px; color: #B0B0B8; margin-bottom: 20px; }
.rp-upload-or { font-size: 13px; color: #B0B0B8; margin: 12px 0; }
.rp-upload-batch { font-size: 12px; color: #B0B0B8; margin-top: 8px; }

/* ===== 按钮 ===== */
.rp-btn-orange {
  background: #F2A23C; border-color: #F2A23C; color: #fff;
  border-radius: 6px; font-size: 13px; padding: 8px 28px; font-weight: 500;
}
.rp-btn-orange:hover { background: #E8962E; border-color: #E8962E; color: #fff; }
.rp-btn-orange:disabled { background: #F5F5F5; border-color: #E0E0E0; color: #C0C4CC; }
.rp-btn-outline {
  border: 1px solid #D0D5DD; color: #606266; border-radius: 6px;
  font-size: 13px; padding: 8px 22px; background: #fff;
}
.rp-btn-outline:hover { border-color: #FFB86C; color: #F2A23C; }

/* ===== 操作栏 ===== */
.rp-action-bar { display: flex; justify-content: center; padding: 0; }
.rp-btn-parse { padding: 10px 48px; font-size: 14px; }

/* ===== 解析进度时间线 ===== */
.rp-progress-tl { display: flex; flex-direction: column; gap: 6px; }
.rp-tl-item {
  display: flex; align-items: center; gap: 14px; padding: 18px 22px;
  background: #fff; border-radius: 8px; border: 1px solid #F0F0F2;
}
.rp-tl-item.processing { border-color: #FFE0B2; background: #FFFAF0; }
.rp-tl-item.done { border-color: #E8F5E9; background: #F6FFF6; }
.rp-tl-icon { width: 20px; height: 20px; flex-shrink: 0; display: flex; align-items: center; }
.rp-spin { animation: rp-rotate 1.2s linear infinite; }
@keyframes rp-rotate { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
.rp-tl-info { flex: 1; }
.rp-tl-title { font-size: 13px; font-weight: 500; color: #1D1D1F; margin-bottom: 2px; }
.rp-tl-desc { font-size: 12px; color: #B0B0B8; }
.rp-tl-tag { font-size: 11px; font-weight: 500; padding: 2px 12px; border-radius: 10px; flex-shrink: 0; }
.rp-tl-tag.orange { background: #FFF0E0; color: #F2A23C; }
.rp-tl-tag.gray { background: #F5F5F5; color: #B0B0B8; }
.rp-tl-tag.green { background: #E8F5E9; color: #67C23A; }

/* ===== 详情页 - 顶部提示 ===== */
.rp-detail-notice {
  display: flex; align-items: center; gap: 8px;
  background: #F6FFF6; border: 1px solid #E8F5E9; border-radius: 8px;
  padding: 12px 16px; margin-bottom: 20px; font-size: 13px; color: #67C23A;
}

/* ===== 详情页 - 基本信息 ===== */
.rp-detail-basic { display: flex; gap: 36px; }
.rp-db-left { display: flex; flex-direction: column; align-items: center; width: 150px; flex-shrink: 0; }
.rp-db-avatar {
  width: 80px; height: 80px; border-radius: 50%; background: #F2A23C;
  display: flex; align-items: center; justify-content: center;
  font-size: 28px; font-weight: 600; color: #fff; margin-bottom: 12px;
}
.rp-db-name { font-size: 18px; font-weight: 600; color: #1D1D1F; margin-bottom: 4px; }
.rp-db-meta { font-size: 13px; color: #8E8E93; }
.rp-db-right { flex: 1; display: flex; flex-direction: column; gap: 16px; }
.rp-db-contact { display: grid; grid-template-columns: 1fr 1fr; gap: 10px 32px; }
.rp-db-ci { font-size: 13px; color: #1D1D1F; display: flex; align-items: center; gap: 8px; }
.rp-db-lbl { font-size: 12px; color: #8E8E93; flex-shrink: 0; width: 56px; }
.rp-db-intent { background: #FAFAFC; border-radius: 8px; padding: 16px 20px; border: 1px solid #F0F0F2; }
.rp-db-intent-title { font-size: 13px; font-weight: 600; color: #1D1D1F; margin-bottom: 12px; }
.rp-db-intent-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px 32px; }
.rp-db-intent-grid > div { font-size: 13px; color: #1D1D1F; display: flex; align-items: center; gap: 8px; }

/* ===== 详情页 - 教育 ===== */
.rp-edu-item { margin-bottom: 12px; }
.rp-edu-item:last-child { margin-bottom: 0; }
.rp-edu-header { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 4px; }
.rp-edu-period { font-size: 12px; color: #F2A23C; font-weight: 500; }
.rp-edu-school { font-size: 14px; font-weight: 600; color: #1D1D1F; }
.rp-edu-degree { font-size: 12px; color: #606266; background: #F5F5F5; padding: 1px 10px; border-radius: 4px; }
.rp-edu-major { font-size: 13px; color: #606266; }
.rp-edu-extra { font-size: 12px; color: #8E8E93; display: flex; flex-wrap: wrap; gap: 16px; }

/* ===== 详情页 - 工作 ===== */
.rp-work-item { margin-bottom: 18px; }
.rp-work-item:last-child { margin-bottom: 0; }
.rp-work-header { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 6px; }
.rp-work-period { font-size: 12px; color: #F2A23C; font-weight: 500; }
.rp-work-company { font-size: 14px; font-weight: 600; color: #1D1D1F; }
.rp-work-pos { font-size: 12px; color: #606266; background: #F5F5F5; padding: 1px 10px; border-radius: 4px; }
.rp-work-points { margin: 4px 0 0; padding-left: 18px; }
.rp-work-points li { font-size: 13px; color: #606266; line-height: 1.8; }

/* ===== 详情页 - 技能 ===== */
.rp-skills-row { display: flex; flex-wrap: wrap; gap: 6px; }
.rp-skill-tag { font-size: 12px; background: #FFF0E0; border-color: #FFE0B2; color: #F2A23C; border-radius: 4px; }

/* ===== 详情页 - 项目 ===== */
.rp-project-item {
  background: #fff; border: 1px solid #F0F0F2; border-radius: 8px;
  padding: 16px; margin-bottom: 12px;
}
.rp-project-item:last-child { margin-bottom: 0; }
.rp-proj-header { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 10px; }
.rp-proj-name { font-size: 14px; font-weight: 600; color: #1D1D1F; }
.rp-proj-role { font-size: 11px; color: #F2A23C; background: #FFF0E0; padding: 1px 8px; border-radius: 4px; }
.rp-proj-time { font-size: 12px; color: #8E8E93; }
.rp-proj-points { margin: 0; padding-left: 0; list-style: none; }
.rp-proj-points li { font-size: 13px; color: #606266; line-height: 1.7; margin-bottom: 4px; }
.rp-pp-label { color: #1D1D1F; font-weight: 500; }

/* ===== 详情页 - 自我评价 ===== */
.rp-self-text { font-size: 13px; color: #606266; line-height: 1.8; margin: 0; }

/* ===== 详情页 - 底部按钮 ===== */
.rp-detail-actions { display: flex; justify-content: center; gap: 16px; padding: 16px 0 32px; }
.rp-detail-actions .rp-btn-outline { min-width: 120px; }
.rp-detail-actions .rp-btn-orange { min-width: 120px; }
.rp-table-footer { display:flex; justify-content:center; padding-top:14px; }
.rp-dialog-body { max-height: 70vh; overflow-y: auto; }
.rp-dialog-footer { display:flex; justify-content:space-between; align-items:center; }
.rp-dialog-footer-left, .rp-dialog-footer-right { display:flex; align-items:center; gap:10px; }
.rp-dialog-match-text { font-size:14px; color:#303133; font-weight:500; white-space:nowrap; }

/* ===== 批量操作工具栏 ===== */
.rp-batch-toolbar { display:flex; align-items:center; gap:12px; padding:0 0 12px; }
.rp-batch-info { font-size:13px; color:#606266; }

/* ===== 编辑模式表单 ===== */
.rp-edit-grid { display:grid; grid-template-columns:repeat(2,1fr); gap:14px 24px; }
.rp-edit-field { display:flex; flex-direction:column; gap:4px; }
.rp-edit-field > label { font-size:12px; color:#8E8E93; }
.rp-edit-field :deep(.el-input__wrapper),
.rp-edit-field :deep(.el-textarea__inner) { border-radius:6px; }
.rp-edit-block-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:16px; }
.rp-edit-block { border:1px solid #F0F0F2; border-radius:8px; padding:16px; margin-bottom:12px; background:#FAFAFC; }
.rp-edit-block:last-child { margin-bottom:0; }
.rp-edit-del { margin-top:10px; }
.rp-edit-grid + .rp-edit-del, .rp-edit-field + .rp-edit-del { margin-top:10px; }
</style>
