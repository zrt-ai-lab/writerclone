<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const articles = ref('')
const analysisLoading = ref(false)
const fileInput = ref(null)

// Save Modal State
const showSaveModal = ref(false)
const styleName = ref('')
const analyzedData = ref(null)
const saving = ref(false)

const triggerUpload = () => {
  fileInput.value.click()
}

const handleFileChange = async (event) => {
  const file = event.target.files[0]
  if (!file) return

  const formData = new FormData()
  formData.append('file', file)

  try {
    const response = await axios.post('/api/v1/parse-file', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    const text = response.data.text
    if (text) {
      if (articles.value) {
        articles.value += '\n\n' + text
      } else {
        articles.value = text
      }
    }
  } catch (error) {
    console.error('File upload failed:', error)
    alert('文件解析失败')
  } finally {
    // Clear input
    event.target.value = ''
  }
}

const analyzeStyle = async () => {
  if (!articles.value.trim()) return
  try {
    analysisLoading.value = true
    const articleList = articles.value.split('\n\n').filter(a => a.trim())
    
    // Call analyze endpoint (does not save anymore)
    const response = await axios.post('/api/v1/analyze-style', {
      articles: articleList
    })
    
    analyzedData.value = response.data
    
    // Auto-save with generated name
    styleName.value = analyzedData.value.style_name || '我的默认风格'
    await saveStyle()
    
  } catch (error) {
    console.error('Analysis failed:', error)
    alert('风格分析失败，请重试')
  } finally {
    analysisLoading.value = false
  }
}

const saveStyle = async () => {
  if (!styleName.value.trim() || !analyzedData.value) return
  
  try {
    saving.value = true
    await axios.post('/api/v1/styles', {
      name: styleName.value,
      profile_data: analyzedData.value
    })
    
    alert(`风格已自动保存：${styleName.value}`)
    router.push('/style-profile')
    
  } catch (error) {
    console.error('Save failed:', error)
    alert('保存失败，请重试')
  } finally {
    saving.value = false
    showSaveModal.value = false
  }
}
</script>

<template>
  <div class="style-training-container">
    <div class="page-header">
      <h2>🎨 训练我的专属风格</h2>
      <p>让AI更懂你，上传更多你的作品，写作助手会越来越像你 ✨</p>
    </div>

    <div class="training-card">
      <div class="card-title">
        <span class="icon">📤</span> 上传我的作品
      </div>
      
      <div class="upload-area">
        <div class="upload-box" @click="triggerUpload">
           <div class="upload-icon">📁</div>
           <p>点击选择文件上传</p>
           <p class="sub-text">支持 .txt .docx .md 格式</p>
           <input 
             type="file" 
             ref="fileInput" 
             style="display: none" 
             accept=".txt,.md,.docx"
             @change="handleFileChange"
           >
        </div>
      </div>

      <div class="divider">或者直接粘贴文本内容</div>

      <div class="text-input-area">
        <textarea 
          v-model="articles" 
          placeholder="在这里粘贴你写过的朋友圈、文章、日记等内容...
建议多粘贴几篇，用空行分隔，让 AI 学得更像你。"
        ></textarea>
        <div class="word-count" v-if="articles.length">{{ articles.length }} 字</div>
      </div>

      <div class="action-bar">
        <button 
          class="primary-btn" 
          @click="analyzeStyle" 
          :disabled="analysisLoading || !articles.trim()"
        >
          <span v-if="analysisLoading" class="loader"></span>
          {{ analysisLoading ? '正在分析风格 DNA...' : '开始分析并训练' }}
        </button>
      </div>
    </div>

    <!-- Save Style Modal (Deprecated/Hidden for Auto-save flow) -->
    <!-- Kept in code just in case fallback is needed, but logic bypasses it now -->

  </div>
</template>

<style scoped>
.style-training-container {
  max-width: 900px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 30px;
}

.page-header h2 {
  font-size: 1.8rem;
  color: #111827;
  margin-bottom: 8px;
}

.page-header p {
  color: #6b7280;
}

.training-card {
  background: white;
  border-radius: 16px;
  padding: 30px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
}

.card-title {
  font-size: 1.2rem;
  font-weight: 600;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.upload-area {
  margin-bottom: 30px;
}

.upload-box {
  border: 2px dashed #e5e7eb;
  border-radius: 12px;
  padding: 40px;
  text-align: center;
  background-color: #f9fafb;
  cursor: pointer;
  transition: all 0.2s;
}

.upload-box:hover {
  border-color: #6366f1;
  background-color: #eef2ff;
}

.upload-icon {
  font-size: 2.5rem;
  margin-bottom: 10px;
}

.sub-text {
  font-size: 0.9rem;
  color: #9ca3af;
  margin-top: 4px;
}

.divider {
  text-align: center;
  color: #9ca3af;
  margin: 20px 0;
  font-size: 0.9rem;
  position: relative;
}

.divider::before, .divider::after {
  content: '';
  position: absolute;
  top: 50%;
  width: 40%;
  height: 1px;
  background-color: #e5e7eb;
}

.divider::before { left: 0; }
.divider::after { right: 0; }

.text-input-area {
  position: relative;
  margin-bottom: 30px;
}

textarea {
  width: 100%;
  height: 200px;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 16px;
  font-size: 1rem;
  resize: vertical;
  outline: none;
  transition: border-color 0.2s;
  box-sizing: border-box;
}

textarea:focus {
  border-color: #6366f1;
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.word-count {
  position: absolute;
  bottom: 12px;
  right: 12px;
  font-size: 0.85rem;
  color: #9ca3af;
  background: rgba(255,255,255,0.8);
  padding: 2px 6px;
  border-radius: 4px;
}

.action-bar {
  display: flex;
  justify-content: flex-end;
}

.primary-btn {
  background: linear-gradient(to right, #4f46e5, #7c3aed);
  color: white;
  border: none;
  padding: 12px 32px;
  border-radius: 10px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s;
}

.primary-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3);
}

.primary-btn:disabled {
  background: #9ca3af;
  cursor: not-allowed;
}

/* Loader */
.loader {
  width: 16px;
  height: 16px;
  border: 2px solid #ffffff;
  border-bottom-color: transparent;
  border-radius: 50%;
  display: inline-block;
  box-sizing: border-box;
  animation: rotation 1s linear infinite;
}

@keyframes rotation {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(4px);
}

.modal-content {
  background: white;
  padding: 30px;
  border-radius: 16px;
  width: 100%;
  max-width: 400px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  animation: modalPop 0.3s ease-out;
}

@keyframes modalPop {
  from { opacity: 0; transform: scale(0.95); }
  to { opacity: 1; transform: scale(1); }
}

.modal-content h3 {
  margin-top: 0;
  margin-bottom: 10px;
  font-size: 1.4rem;
  color: #111827;
}

.modal-content p {
  color: #6b7280;
  margin-bottom: 20px;
}

.input-group input {
  width: 100%;
  padding: 12px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 1rem;
  margin-bottom: 24px;
  box-sizing: border-box;
}

.input-group input:focus {
  outline: none;
  border-color: #6366f1;
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.cancel-btn {
  background: white;
  border: 1px solid #e5e7eb;
  color: #374151;
  padding: 10px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 500;
}

.save-btn {
  background: #4f46e5;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 6px;
}

.save-btn:disabled {
  background: #9ca3af;
  cursor: not-allowed;
}

.loader-sm {
  width: 14px;
  height: 14px;
  border: 2px solid #ffffff;
  border-bottom-color: transparent;
  border-radius: 50%;
  display: inline-block;
  animation: rotation 1s linear infinite;
}
</style>
