<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const styles = ref([])
const loading = ref(true)
const selectedStyle = ref(null) // For modal detail view
const showDetailModal = ref(false)

const formatDate = (dateStr) => {
  if (!dateStr) return '刚刚'
  return new Date(dateStr).toLocaleDateString()
}

const fetchStyles = async () => {
  try {
    loading.value = true
    const response = await axios.get('/api/v1/styles')
    styles.value = response.data
  } catch (error) {
    console.error('Failed to fetch styles:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchStyles()
})

const goToTraining = () => {
  router.push('/style-training')
}

const viewStyleDetail = (style) => {
  selectedStyle.value = style
  showDetailModal.value = true
}

const deleteStyle = async (styleId) => {
  if (!confirm('确定要删除这个风格档案吗？删除后无法恢复。')) return
  try {
    await axios.delete(`/api/v1/styles/${styleId}`)
    styles.value = styles.value.filter(s => s.id !== styleId)
  } catch (error) {
    console.error('Delete failed:', error)
    alert('删除失败')
  }
}

// --- Detail View Logic (extracted from previous single view) ---

const safeGet = (path, defaultVal = null) => {
  if (!selectedStyle.value || !selectedStyle.value.profile_data) return defaultVal
  const keys = path.split('.')
  let curr = selectedStyle.value.profile_data
  for (const key of keys) {
    if (curr && curr[key] !== undefined) {
      curr = curr[key]
    } else {
      return defaultVal
    }
  }
  return curr
}

const radarData = computed(() => safeGet('base_profile.radar_chart') || {})
const language = computed(() => safeGet('language_style') || {})
const structure = computed(() => safeGet('content_structure') || {})
const emotion = computed(() => safeGet('emotional_tone') || {})

const radarPointsArray = computed(() => {
  const data = radarData.value || {}
  const values = [
    data.rationality || 50,
    data.humor || 50,
    data.rhetoric || 50,
    data.interactivity || 50,
    data.depth || 50
  ]
  
  const center = { x: 120, y: 100 }
  const radius = 80
  const angleStep = (Math.PI * 2) / 5
  
  const points = values.map((val, index) => {
    const angle = index * angleStep - Math.PI / 2
    const r = (val / 100) * radius
    return {
      x: center.x + r * Math.cos(angle),
      y: center.y + r * Math.sin(angle)
    }
  })
  
  return points
})

const radarPoints = computed(() => {
  return radarPointsArray.value.map(p => `${p.x},${p.y}`).join(' ')
})
</script>

<template>
  <div class="style-list-container">
    <div class="page-header">
      <div class="header-left">
        <h2>📚 我的风格库</h2>
        <p>管理你的写作分身，适应不同场景</p>
      </div>
      <button class="primary-btn" @click="goToTraining">
        ➕ 新增风格
      </button>
    </div>

    <div v-if="loading" class="loading-state">
      <div class="loader"></div>
      <p>加载中...</p>
    </div>

    <div v-else-if="styles.length === 0" class="empty-state">
      <div class="empty-icon">🧬</div>
      <h3>暂无风格档案</h3>
      <p>你还没有训练过任何风格，快去创建一个吧！</p>
      <button class="primary-btn" @click="goToTraining">去训练</button>
    </div>

    <div v-else class="styles-grid">
      <div v-for="style in styles" :key="style.id" class="style-card">
        <div class="card-top">
          <div class="style-icon">🎨</div>
          <div class="style-info">
            <h3>{{ style.name }}</h3>
            <span class="date">{{ formatDate(style.created_at) }}</span>
          </div>
          <button class="delete-btn" @click.stop="deleteStyle(style.id)">🗑️</button>
        </div>
        
        <div class="card-summary">
          {{ style.profile_data?.base_profile?.writing_style_summary || style.profile_data?.writing_style_summary || '暂无描述' }}
        </div>
        
        <div class="card-tags">
          <span v-for="tag in (style.profile_data?.base_profile?.personal_tags || []).slice(0, 3)" :key="tag" class="tag-sm">
            {{ tag }}
          </span>
        </div>
        
        <button class="view-btn" @click="viewStyleDetail(style)">查看详情</button>
      </div>
    </div>

    <!-- Detail Modal -->
    <div v-if="showDetailModal" class="modal-overlay" @click.self="showDetailModal = false">
      <div class="modal-content-lg">
        <button class="close-modal" @click="showDetailModal = false">×</button>
        
        <div class="modal-header">
          <h2>{{ selectedStyle?.name }}</h2>
          <span class="badge">风格详情</span>
        </div>

        <div class="profile-content-scroll">
           <!-- Overview Card -->
          <div class="profile-section">
            <div class="section-header">
              <h3>🧬 写作 DNA</h3>
            </div>
            
            <div class="summary-box">
              "{{ safeGet('base_profile.writing_style_summary') || safeGet('writing_style_summary', '暂无总结') }}"
            </div>

            <!-- Radar Chart -->
            <div class="radar-container">
              <svg viewBox="0 0 240 200" class="radar-chart">
                <!-- Grid -->
                <polygon points="120,20 215,51 215,149 120,180 25,149 25,51" fill="#f9fafb" stroke="#e5e7eb" />
                <polygon points="120,46 183,67 183,132 120,153 57,132 57,67" fill="none" stroke="#e5e7eb" />
                
                <!-- Axes -->
                <line x1="120" y1="100" x2="120" y2="20" stroke="#e5e7eb" />
                <line x1="120" y1="100" x2="215" y2="51" stroke="#e5e7eb" />
                <line x1="120" y1="100" x2="215" y2="149" stroke="#e5e7eb" />
                <line x1="120" y1="100" x2="120" y2="180" stroke="#e5e7eb" />
                <line x1="120" y1="100" x2="25" y2="149" stroke="#e5e7eb" />
                <line x1="120" y1="100" x2="25" y2="51" stroke="#e5e7eb" />

                <!-- Data -->
                <polygon :points="radarPoints" fill="rgba(99, 102, 241, 0.2)" stroke="#6366f1" stroke-width="2" />
                <circle v-for="(point, index) in radarPointsArray" :key="index" :cx="point.x" :cy="point.y" r="3" fill="#6366f1" />

                <!-- Labels -->
                <text x="120" y="15" text-anchor="middle" class="radar-label">理性 {{ radarData.rationality }}</text>
                <text x="220" y="50" text-anchor="start" class="radar-label">幽默 {{ radarData.humor }}</text>
                <text x="220" y="160" text-anchor="start" class="radar-label">文采 {{ radarData.rhetoric }}</text>
                <text x="20" y="160" text-anchor="end" class="radar-label">互动 {{ radarData.interactivity }}</text>
                <text x="20" y="50" text-anchor="end" class="radar-label">深度 {{ radarData.depth }}</text>
              </svg>
            </div>
          </div>

          <!-- Features Grid -->
          <div class="features-grid-modal">
            <!-- Language -->
            <div class="feature-box">
              <h4>📝 语言特征</h4>
              <ul>
                <li><strong>句式:</strong> {{ language.sentence_structure || language.sentence_complexity }}</li>
                <li><strong>词汇:</strong> {{ language.vocabulary || language.vocabulary_level }}</li>
                <li><strong>修辞:</strong> {{ Array.isArray(language.rhetoric || language.rhetoric_devices) ? (language.rhetoric || language.rhetoric_devices).join(', ') : (language.rhetoric || language.rhetoric_devices) }}</li>
              </ul>
            </div>

            <!-- Structure -->
            <div class="feature-box">
              <h4>🏗️ 内容结构</h4>
              <ul>
                <li><strong>开篇:</strong> {{ structure.opening || structure.opening_pattern }}</li>
                <li><strong>视角:</strong> {{ structure.narrative_perspective || structure.narrative_rhythm }}</li>
                <li><strong>结尾:</strong> {{ structure.ending || structure.logical_pattern }}</li>
              </ul>
            </div>

            <!-- Emotion -->
            <div class="feature-box">
              <h4>🎭 情感基调</h4>
              <ul>
                <li><strong>主导:</strong> <span class="highlight">{{ emotion.base_tone || emotion.primary_emotion }}</span></li>
                <li><strong>强度:</strong> {{ emotion.emotional_intensity || emotion.emotion_intensity }}</li>
              </ul>
            </div>
          </div>

           <div class="advice-box">
            <h4>💡 写作建议</h4>
            <p>{{ selectedStyle?.profile_data?.writing_advice }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.style-list-container {
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.page-header h2 {
  font-size: 1.8rem;
  color: #111827;
  margin: 0 0 4px 0;
}

.page-header p {
  color: #6b7280;
  margin: 0;
}

.primary-btn {
  background: var(--primary-color);
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.primary-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3);
}

.styles-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.style-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  transition: all 0.2s;
  border: 1px solid #e5e7eb;
  display: flex;
  flex-direction: column;
}

.style-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1);
  border-color: var(--primary-color);
}

.card-top {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}

.style-icon {
  font-size: 2rem;
  background: #eef2ff;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
}

.style-info {
  flex: 1;
}

.style-info h3 {
  margin: 0 0 4px 0;
  font-size: 1.1rem;
  color: #111827;
}

.style-info .date {
  font-size: 0.8rem;
  color: #9ca3af;
}

.delete-btn {
  background: none;
  border: none;
  cursor: pointer;
  opacity: 0.5;
  font-size: 1.1rem;
  transition: opacity 0.2s;
}

.delete-btn:hover {
  opacity: 1;
  color: #ef4444;
}

.card-summary {
  font-size: 0.9rem;
  color: #4b5563;
  line-height: 1.5;
  margin-bottom: 16px;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  flex: 1;
}

.card-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 16px;
}

.tag-sm {
  background: #f3f4f6;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.75rem;
  color: #6b7280;
}

.view-btn {
  width: 100%;
  background: white;
  border: 1px solid #e5e7eb;
  padding: 8px;
  border-radius: 6px;
  cursor: pointer;
  color: #374151;
  font-weight: 500;
  transition: all 0.2s;
}

.view-btn:hover {
  background: #f9fafb;
  border-color: #d1d5db;
}

/* Loading & Empty */
.loading-state, .empty-state {
  text-align: center;
  padding: 60px;
  color: #6b7280;
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 10px;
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

.modal-content-lg {
  background: white;
  width: 90%;
  max-width: 800px;
  max-height: 90vh;
  border-radius: 16px;
  box-shadow: 0 20px 25px -5px rgba(0,0,0,0.1);
  display: flex;
  flex-direction: column;
  position: relative;
}

.close-modal {
  position: absolute;
  top: 16px;
  right: 16px;
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #9ca3af;
  z-index: 10;
}

.modal-header {
  padding: 20px 30px;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  align-items: center;
  gap: 12px;
}

.modal-header h2 {
  margin: 0;
  font-size: 1.4rem;
}

.badge {
  background: #eef2ff;
  color: var(--primary-color);
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: 600;
}

.profile-content-scroll {
  padding: 30px;
  overflow-y: auto;
}

.summary-box {
  background: #f9fafb;
  padding: 16px;
  border-radius: 8px;
  font-style: italic;
  color: #4b5563;
  margin-bottom: 24px;
  text-align: center;
  border: 1px dashed #e5e7eb;
}

.radar-container {
  display: flex;
  justify-content: center;
  margin-bottom: 30px;
}

.radar-chart {
  width: 280px;
  height: 200px;
  overflow: visible;
}

.radar-label {
  font-size: 10px;
  fill: #6b7280;
  font-family: sans-serif;
}

.features-grid-modal {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.feature-box {
  background: #f9fafb;
  padding: 16px;
  border-radius: 10px;
}

.feature-box h4 {
  margin: 0 0 10px 0;
  color: #111827;
  border-bottom: 2px solid #e5e7eb;
  padding-bottom: 6px;
  display: inline-block;
}

.feature-box ul {
  margin: 0;
  padding: 0;
  list-style: none;
}

.feature-box li {
  margin-bottom: 8px;
  font-size: 0.9rem;
  color: #4b5563;
}

.highlight {
  color: var(--primary-color);
  font-weight: 600;
}

.advice-box {
  background: #fffbeb;
  border: 1px solid #fcd34d;
  padding: 20px;
  border-radius: 10px;
}

.advice-box h4 {
  margin: 0 0 8px 0;
  color: #92400e;
}

.advice-box p {
  margin: 0;
  color: #b45309;
  font-size: 0.95rem;
  line-height: 1.6;
}
</style>
