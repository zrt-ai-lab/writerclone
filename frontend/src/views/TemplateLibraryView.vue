<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import axios from 'axios'
import { useRoute } from 'vue-router'
import { marked } from 'marked'

const route = useRoute()
const API_BASE = '/api/v1'
const templates = ref([])
const activeTab = ref('library') // library, create, format
const loading = ref(false)

// Formatting
const formatContent = ref('')
const selectedTemplateId = ref(null)
const formatResult = ref('')
const formatting = ref(false)

// Creating
const newTemplate = ref({
  name: '',
  description: '',
  scene: 'general',
  structure: '',
  parameters: {}
})

onMounted(() => {
  fetchTemplates()
})

watch(
  () => route.path,
  () => {
    fetchTemplates()
  }
)

const fetchTemplates = async () => {
  loading.value = true
  try {
    const token = localStorage.getItem('token')
    const res = await axios.get(`${API_BASE}/templates`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    templates.value = res.data
  } catch (err) {
    console.error('Failed to load templates', err)
    alert('加载模板失败')
  } finally {
    loading.value = false
  }
}

const createTemplate = async () => {
  if (!newTemplate.value.name || !newTemplate.value.structure) {
    alert('请填写模板名称和排版结构要求')
    return
  }
  
  try {
    const token = localStorage.getItem('token')
    await axios.post(`${API_BASE}/templates`, newTemplate.value, {
      headers: { Authorization: `Bearer ${token}` }
    })
    alert('模板创建成功')
    newTemplate.value = { name: '', description: '', scene: 'general', structure: '', parameters: {} }
    activeTab.value = 'library'
    fetchTemplates()
  } catch (err) {
    console.error(err)
    alert('创建失败')
  }
}

const deleteTemplate = async (id) => {
  if (!confirm('确定删除该模板吗？')) return
  
  try {
    const token = localStorage.getItem('token')
    await axios.delete(`${API_BASE}/templates/${id}`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    fetchTemplates()
  } catch (err) {
    console.error(err)
    alert('删除失败，可能没有权限')
  }
}

const runFormat = async () => {
  if (!formatContent.value) return
  
  formatting.value = true
  formatResult.value = ''
  
  try {
    const token = localStorage.getItem('token')
    const response = await fetch(`${API_BASE}/format-stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        content: formatContent.value,
        template_id: selectedTemplateId.value
      })
    })

    if (!response.ok) throw new Error('Format failed')

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      
      // Keep the last line in buffer as it might be incomplete
      buffer = lines.pop()
      
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6))
            if (data.content) {
              formatResult.value += data.content
            } else if (data.text) {
               // Fallback for some endpoints
               formatResult.value += data.text
            }
          } catch (e) {
            console.error('Parse error', e)
          }
        }
      }
    }
    
    // Process any remaining buffer (though unlikely for SSE which ends with \n\n)
    if (buffer.startsWith('data: ')) {
      try {
        const data = JSON.parse(buffer.slice(6))
        if (data.content) formatResult.value += data.content
      } catch (e) {}
    }
  } catch (err) {
    console.error(err)
    alert('排版失败')
  } finally {
    formatting.value = false
  }
}

const compiledMarkdown = computed(() => {
  return marked(formatResult.value)
})

const selectForFormat = (template) => {
  selectedTemplateId.value = template.id
  activeTab.value = 'format'
}
</script>

<template>
  <div class="template-library">
    <div class="header">
      <h1>排版模版库</h1>
      <div class="tabs">
        <button :class="{ active: activeTab === 'library' }" @click="activeTab = 'library'">📚 模版库</button>
        <button :class="{ active: activeTab === 'create' }" @click="activeTab = 'create'">➕ 新建模版</button>
        <button :class="{ active: activeTab === 'format' }" @click="activeTab = 'format'">✨ 智能排版</button>
      </div>
    </div>

    <!-- Library Tab -->
    <div v-if="activeTab === 'library'" class="library-view">
      <div v-if="loading" class="loading">加载中...</div>
      <div v-else class="template-grid">
        <div v-for="t in templates" :key="t.id" class="template-card">
          <div class="card-header">
            <h3>{{ t.name }}</h3>
            <span class="scene-tag">{{ t.scene }}</span>
          </div>
          <p class="desc">{{ t.description || '暂无描述' }}</p>
          <div class="structure-preview" :title="t.structure">
            {{ t.structure.substring(0, 50) }}...
          </div>
          <div class="card-actions">
            <button @click="selectForFormat(t)" class="btn-primary-sm">试用</button>
            <button v-if="t.user_id" @click="deleteTemplate(t.id)" class="btn-danger-sm">删除</button>
            <span v-else class="system-badge">系统</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Create Tab -->
    <div v-if="activeTab === 'create'" class="create-view">
      <div class="form-container">
        <h2>创建新排版模版</h2>
        <div class="form-group">
          <label>模版名称</label>
          <input v-model="newTemplate.name" placeholder="例如：小红书爆款模版" />
        </div>
        <div class="form-group">
          <label>适用场景</label>
          <select v-model="newTemplate.scene">
            <option value="general">通用</option>
            <option value="xiaohongshu">小红书</option>
            <option value="wechat">公众号</option>
            <option value="linkedin">LinkedIn</option>
            <option value="email">邮件</option>
          </select>
        </div>
        <div class="form-group">
          <label>描述</label>
          <input v-model="newTemplate.description" placeholder="简要描述该模版的特点" />
        </div>
        <div class="form-group">
          <label>排版结构指令 (AI Prompt)</label>
          <textarea 
            v-model="newTemplate.structure" 
            rows="6" 
            placeholder="例如：
1. 标题：使用Emoji吸引眼球
2. 正文：分段短小，多用空行
3. 结尾：添加互动问题和Hashtag"
          ></textarea>
          <small>这段文字将作为指令发送给AI，请清晰描述你希望的排版格式。</small>
        </div>
        <button @click="createTemplate" class="btn-primary">保存模版</button>
      </div>
    </div>

    <!-- Format Tab -->
    <div v-if="activeTab === 'format'" class="format-view">
      <div class="format-container">
        <div class="input-section">
          <h3>1. 输入原始内容</h3>
          <textarea v-model="formatContent" placeholder="粘贴你需要排版的文章内容..." class="content-input"></textarea>
          
          <div class="options">
            <label>选择模版：</label>
            <select v-model="selectedTemplateId">
              <option :value="null">如果不选，将使用通用优化</option>
              <option v-for="t in templates" :key="t.id" :value="t.id">
                {{ t.name }}
              </option>
            </select>
          </div>
          
          <button @click="runFormat" :disabled="formatting" class="btn-primary btn-block">
            {{ formatting ? '排版中...' : '✨ 开始智能排版' }}
          </button>
        </div>
        
        <div class="output-section">
          <h3>2. 排版结果</h3>
          <div class="result-box" v-if="formatResult">
            <div class="markdown-body" v-html="compiledMarkdown"></div>
            <button class="copy-btn" @click="navigator.clipboard.writeText(formatResult)">复制</button>
          </div>
          <div v-else class="placeholder">
            排版后的内容将显示在这里
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.template-library {
  padding: 0 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.tabs {
  display: flex;
  gap: 10px;
  background: #fff;
  padding: 5px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.tabs button {
  padding: 8px 16px;
  border: none;
  background: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  color: #6b7280;
  transition: all 0.2s;
}

.tabs button.active {
  background: #eff6ff;
  color: #4f46e5;
}

/* Library Grid */
.template-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.template-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
  border: 1px solid #e5e7eb;
  transition: transform 0.2s;
}

.template-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.card-header h3 {
  margin: 0;
  font-size: 1.1rem;
  color: #1f2937;
}

.scene-tag {
  background: #f3f4f6;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 0.8rem;
  color: #6b7280;
}

.desc {
  color: #6b7280;
  font-size: 0.9rem;
  margin-bottom: 15px;
  height: 40px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.structure-preview {
  background: #f9fafb;
  padding: 10px;
  border-radius: 6px;
  font-size: 0.85rem;
  color: #4b5563;
  margin-bottom: 15px;
  font-family: monospace;
}

.card-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.system-badge {
  font-size: 0.8rem;
  color: #9ca3af;
  background: #f3f4f6;
  padding: 4px 8px;
  border-radius: 4px;
}

/* Create Form */
.form-container {
  background: white;
  padding: 30px;
  border-radius: 12px;
  max-width: 600px;
  margin: 0 auto;
  box-shadow: 0 4px 6px rgba(0,0,0,0.05);
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #374151;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 10px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 0.95rem;
}

.form-group small {
  display: block;
  margin-top: 5px;
  color: #6b7280;
}

/* Format View */
.format-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 30px;
  height: calc(100vh - 240px);
  min-height: 500px;
}

@media (max-width: 1024px) {
  .format-container {
    grid-template-columns: 1fr;
    height: auto;
    min-height: 0;
  }

  .input-section, .output-section {
    height: 500px;
  }
}

.input-section, .output-section {
  background: white;
  padding: 20px;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 4px 6px rgba(0,0,0,0.05);
  min-width: 0; /* Important for grid/flex child overflow */
  overflow: hidden; /* 关键：防止内容撑开容器 */
  height: 100%; /* 确保占满 grid 区域 */
}

.content-input {
  flex: 1;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 15px;
  resize: none;
  font-family: inherit;
  margin-bottom: 20px;
}

.options {
  margin-bottom: 20px;
}

.options select {
  width: 100%;
  padding: 10px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
}

.result-box {
  flex: 1;
  background: #f9fafb;
  border-radius: 8px;
  padding: 20px;
  overflow-y: auto;
  position: relative;
  min-height: 0; /* 关键：在 flex item 中启用滚动 */
}

.markdown-body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
  line-height: 1.6;
}

.markdown-body :deep(h1) { font-size: 1.5em; margin-bottom: 0.5em; border-bottom: 1px solid #eaecef; padding-bottom: 0.3em; }
.markdown-body :deep(h2) { font-size: 1.3em; margin-bottom: 0.5em; border-bottom: 1px solid #eaecef; padding-bottom: 0.3em; }
.markdown-body :deep(p) { margin-bottom: 1em; }
.markdown-body :deep(ul), .markdown-body :deep(ol) { padding-left: 2em; margin-bottom: 1em; }
.markdown-body :deep(code) { background-color: rgba(27,31,35,0.05); border-radius: 3px; padding: 0.2em 0.4em; }
.markdown-body :deep(pre) { background-color: #f6f8fa; padding: 16px; overflow: auto; border-radius: 3px; }
.markdown-body :deep(blockquote) { color: #6a737d; border-left: 0.25em solid #dfe2e5; padding: 0 1em; margin: 0 0 16px 0; }

.placeholder {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  background: #f9fafb;
  border-radius: 8px;
  border: 2px dashed #e5e7eb;
}

.copy-btn {
  position: absolute;
  top: 10px;
  right: 10px;
  padding: 5px 10px;
  background: white;
  border: 1px solid #d1d5db;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
}

/* Buttons */
.btn-primary {
  background: #4f46e5;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: #4338ca;
}

.btn-primary:disabled {
  background: #a5b4fc;
  cursor: not-allowed;
}

.btn-block {
  width: 100%;
}

.btn-primary-sm {
  background: #eef2ff;
  color: #4f46e5;
  border: none;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
}

.btn-primary-sm:hover {
  background: #e0e7ff;
}

.btn-danger-sm {
  background: #fee2e2;
  color: #dc2626;
  border: none;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
  margin-left: 10px;
}

.btn-danger-sm:hover {
  background: #fecaca;
}
</style>
