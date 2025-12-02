<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import axios from 'axios'
import { marked } from 'marked'
import { useRoute } from 'vue-router'

const route = useRoute()
const works = ref([])
const loading = ref(true)

const searchQuery = computed(() => route.query.q || '')

const filteredWorks = computed(() => {
  if (!searchQuery.value) return works.value
  const query = searchQuery.value.toLowerCase()
  return works.value.filter(work => 
    work.title.toLowerCase().includes(query) || 
    work.content.toLowerCase().includes(query) ||
    (work.scene && work.scene.toLowerCase().includes(query))
  )
})
const showEditModal = ref(false)
const currentEditingWork = ref(null)
const editForm = ref({ title: '', content: '' })

const fetchWorks = async () => {
  try {
    const response = await axios.get('/api/v1/works')
    if (Array.isArray(response.data)) {
      works.value = response.data
    } else {
      console.error('Expected array of works but got:', typeof response.data)
      works.value = []
    }
  } catch (error) {
    console.error('Failed to fetch works:', error)
    works.value = []
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchWorks()
})

watch(
  () => route.path,
  () => {
    fetchWorks()
  }
)

const handleCopy = (content) => {
  navigator.clipboard.writeText(content).then(() => {
    alert('已复制到剪贴板')
  })
}

const handleDelete = async (id) => {
  if (confirm('确定要删除这篇作品吗？')) {
    try {
      await axios.delete(`/api/v1/works/${id}`)
      works.value = works.value.filter(w => w.id !== id)
    } catch (error) {
      alert('删除失败')
    }
  }
}

const startEdit = (work) => {
  currentEditingWork.value = work
  editForm.value = {
    title: work.title,
    content: work.content
  }
  showEditModal.value = true
}

const cancelEdit = () => {
  showEditModal.value = false
  currentEditingWork.value = null
}

const saveEdit = async () => {
  if (!currentEditingWork.value) return
  try {
    await axios.put(`/api/v1/works/${currentEditingWork.value.id}`, {
      title: editForm.value.title,
      content: editForm.value.content,
      scene: currentEditingWork.value.scene
    })
    // Update local list
    const index = works.value.findIndex(w => w.id === currentEditingWork.value.id)
    if (index !== -1) {
      works.value[index].title = editForm.value.title
      works.value[index].content = editForm.value.content
    }
    showEditModal.value = false
    alert('更新成功')
  } catch (error) {
    console.error('Update failed', error)
    alert('更新失败')
  }
}

const compiledMarkdown = computed(() => {
  return marked(editForm.value.content || '')
})

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString()
}
</script>

<template>
  <div class="works-container">
    <div class="works-header">
      <h2>📁 我的作品库 {{ searchQuery ? `(搜索: "${searchQuery}")` : '' }}</h2>
    </div>

    <div v-if="loading" class="loading">加载中...</div>

    <div v-else-if="filteredWorks.length === 0" class="empty-state">
      <div class="empty-card">
        <div class="empty-icon">📝</div>
        <h3 v-if="searchQuery">没有找到相关作品</h3>
        <h3 v-else>还没有任何作品</h3>
        <p v-if="!searchQuery">开始创作你的第一篇内容吧！</p>
        <button class="btn-primary" @click="$router.push('/workspace')">✍️ 开始写作</button>
      </div>
    </div>

    <div v-else class="works-list">
      <div v-for="work in filteredWorks" :key="work.id" class="work-card">
        <div class="work-header">
          <span class="scene-tag">{{ work.scene || '未分类' }}</span>
          <span class="date">{{ formatDate(work.created_at) }}</span>
        </div>
        <h3 class="work-title">{{ work.title }}</h3>
        <p class="work-preview">{{ work.content }}</p>
        <div class="work-actions">
          <button class="action-btn" @click="handleCopy(work.content)">📋 复制</button>
          <button class="action-btn" @click="startEdit(work)">✏️ 编辑</button>
          <button class="action-btn delete" @click="handleDelete(work.id)">🗑️ 删除</button>
        </div>
      </div>
    </div>

    <!-- Full Screen Edit Modal -->
    <div v-if="showEditModal" class="modal-overlay">
      <div class="modal-container">
        <div class="modal-header">
          <input v-model="editForm.title" class="modal-title-input" placeholder="请输入标题">
          <div class="modal-actions">
             <span class="scene-badge" v-if="currentEditingWork">{{ currentEditingWork.scene }}</span>
             <button class="btn-secondary" @click="cancelEdit">取消</button>
             <button class="btn-primary" @click="saveEdit">💾 保存修改</button>
          </div>
        </div>
        
        <div class="editor-split-view">
          <!-- Left: Editor -->
          <div class="editor-pane">
            <div class="pane-header">✏️ 编辑区 (Markdown)</div>
            <textarea v-model="editForm.content" class="markdown-editor" placeholder="# 开始写作..."></textarea>
          </div>
          
          <!-- Right: Preview -->
          <div class="preview-pane">
            <div class="pane-header">👁️ 实时预览</div>
            <div class="markdown-body" v-html="compiledMarkdown"></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.works-container {
  max-width: 1000px;
  margin: 0 auto;
}

.works-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.works-header h2 {
  margin: 0;
  color: #111827;
}


.loading {
  text-align: center;
  padding: 40px;
  color: #6b7280;
}

.empty-state {
  display: flex;
  justify-content: center;
  padding: 40px 0;
}

.empty-card {
  text-align: center;
  padding: 60px;
  background: white;
  border-radius: 16px;
  color: #6b7280;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
  max-width: 400px;
  width: 100%;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 20px;
}

.empty-card h3 {
  font-size: 1.5rem;
  color: #111827;
  margin-bottom: 10px;
}

.empty-card p {
  margin-bottom: 30px;
}

.btn-primary {
  background: linear-gradient(to right, #4f46e5, #7c3aed);
  color: white;
  border: none;
  padding: 12px 32px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
}

.works-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.work-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  border: 1px solid #f3f4f6;
  transition: transform 0.2s;
}

.work-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 12px -1px rgba(0,0,0,0.1);
}

.work-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.scene-tag {
  background: #eef2ff;
  color: #4f46e5;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.8rem;
}

.date {
  font-size: 0.8rem;
  color: #9ca3af;
}

.work-title {
  font-size: 1.1rem;
  margin: 0 0 8px 0;
  color: #111827;
}

.work-preview {
  font-size: 0.9rem;
  color: #4b5563;
  line-height: 1.5;
  margin-bottom: 16px;
  max-height: 150px;
  overflow-y: auto;
  white-space: pre-wrap;
}

.work-actions {
  display: flex;
  gap: 8px;
  border-top: 1px solid #f3f4f6;
  padding-top: 12px;
}

.action-btn {
  background: none;
  border: none;
  color: #6b7280;
  font-size: 0.85rem;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
}

.action-btn:hover {
  background: #f9fafb;
  color: #4f46e5;
}

.action-btn.delete:hover {
  color: #ef4444;
  background: #fef2f2;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  backdrop-filter: blur(4px);
}

.modal-container {
  width: 90vw;
  height: 90vh;
  background: white;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
  overflow: hidden;
}

.modal-header {
  padding: 16px 24px;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #f9fafb;
}

.modal-title-input {
  font-size: 1.25rem;
  font-weight: 600;
  border: none;
  background: transparent;
  outline: none;
  flex: 1;
  color: #111827;
}

.modal-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.scene-badge {
  background: #eef2ff;
  color: #4f46e5;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 500;
}

.btn-secondary {
  background: white;
  border: 1px solid #d1d5db;
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  color: #374151;
}

.btn-secondary:hover {
  background: #f3f4f6;
}

.editor-split-view {
  display: flex;
  flex: 1;
  min-height: 0; /* Important for nested flex scroll */
}

.editor-pane, .preview-pane {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.editor-pane {
  border-right: 1px solid #e5e7eb;
}

.pane-header {
  padding: 8px 16px;
  font-size: 0.85rem;
  font-weight: 600;
  color: #6b7280;
  background: #f9fafb;
  border-bottom: 1px solid #e5e7eb;
}

.markdown-editor {
  flex: 1;
  resize: none;
  border: none;
  padding: 20px;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', 'Consolas', 'source-code-pro', monospace;
  font-size: 16px;
  line-height: 1.6;
  outline: none;
  background: #fff;
}

.preview-pane {
  background: #fff;
  overflow-y: auto;
}

.markdown-body {
  padding: 20px 40px;
  font-size: 16px;
  line-height: 1.6;
  color: #24292f;
}

.markdown-body :deep(h1) { font-size: 2em; padding-bottom: 0.3em; border-bottom: 1px solid #eaecef; }
.markdown-body :deep(h2) { font-size: 1.5em; padding-bottom: 0.3em; border-bottom: 1px solid #eaecef; }
.markdown-body :deep(h3) { font-size: 1.25em; }
.markdown-body :deep(p) { margin-bottom: 16px; }
.markdown-body :deep(ul), .markdown-body :deep(ol) { padding-left: 2em; margin-bottom: 16px; }
.markdown-body :deep(blockquote) { color: #6a737d; border-left: 0.25em solid #dfe2e5; padding: 0 1em; margin: 0 0 16px 0; }
.markdown-body :deep(code) { background-color: rgba(27,31,35,0.05); border-radius: 3px; padding: 0.2em 0.4em; font-family: monospace; }
.markdown-body :deep(pre) { background-color: #f6f8fa; border-radius: 3px; padding: 16px; overflow: auto; }
.markdown-body :deep(pre code) { background: none; padding: 0; }
</style>
