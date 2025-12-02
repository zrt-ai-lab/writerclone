<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const works = ref([])
const username = localStorage.getItem('username') || '用户'
const quickTopic = ref('')

onMounted(async () => {
  try {
    const response = await axios.get('/api/v1/works')
    // Sort by created_at desc if not already sorted
    works.value = response.data.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
  } catch (error) {
    console.error('Failed to fetch works')
  }
})

const recentWorks = computed(() => works.value.slice(0, 3))

const stats = computed(() => {
  const total = works.value.length
  const today = works.value.filter(w => {
     const date = new Date(w.created_at)
     const now = new Date()
     return date.toDateString() === now.toDateString()
  }).length
  
  const sceneCounts = {}
  works.value.forEach(w => {
     const s = w.scene || '未分类'
     sceneCounts[s] = (sceneCounts[s] || 0) + 1
  })
  
  const topScenes = Object.entries(sceneCounts)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 3)
    
  return { total, today, topScenes }
})

const quickScenes = [
  { name: '朋友圈', icon: '💬' },
  { name: '小红书', icon: '📱' },
  { name: '公众号', icon: '📄' },
  { name: '工作汇报', icon: '💼' },
  { name: '邮件', icon: '📧' },
  { name: '微博', icon: '🐦' },
  { name: '日记', icon: '📝' },
  { name: '自定义', icon: '➕' }
]

const navigateTo = (scene) => {
  router.push({ path: '/workspace', query: { scene } })
}

const handleQuickStart = () => {
  router.push({ 
    path: '/workspace', 
    query: { 
      scene: '自定义',
      topic: quickTopic.value 
    } 
  })
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  // Simple relative time or short date
  return date.toLocaleDateString()
}
</script>

<template>
  <div class="home-container">
    <div class="welcome-section">
      <h2>早上好，{{ username }} 👋</h2>
      <div class="search-hero">
        <div class="hero-text">✨ 今天想写点什么？</div>
        <div class="hero-input-box">
          <input 
            v-model="quickTopic" 
            type="text" 
            placeholder="📝 简单描述你想写的内容..." 
            @keyup.enter="handleQuickStart"
            class="hero-input"
          >
          <button class="btn btn-primary start-btn" @click="handleQuickStart">开始写作</button>
        </div>
      </div>
    </div>

    <div class="section-title">💡 快捷场景</div>
    <div class="quick-scenes-grid">
      <div 
        v-for="scene in quickScenes" 
        :key="scene.name" 
        class="scene-card"
        @click="navigateTo(scene.name)"
      >
        <div class="scene-icon">{{ scene.icon }}</div>
        <div class="scene-name">{{ scene.name }}</div>
      </div>
    </div>

    <div class="dashboard-grid">
      <div class="card stats-card">
        <div class="card-header">
          <h3>📊 创作概览</h3>
        </div>
        <div class="stats-content">
          <div class="stat-item big">
            <span class="stat-value">{{ stats.total }}</span>
            <span class="stat-label">总作品数</span>
          </div>
          
          <div class="stat-row mt-4">
            <span class="label">今日新增</span>
            <span class="value">+{{ stats.today }} 篇</span>
          </div>
          
          <div class="divider"></div>
          
          <div class="stat-scenes">
            <div class="stat-title-sm">常写场景</div>
            <div v-if="stats.topScenes.length === 0" class="empty-stat">暂无数据</div>
            <div v-else v-for="(item, index) in stats.topScenes" :key="item[0]" class="scene-stat-row">
               <span class="scene-name">{{ item[0] }}</span>
               <span class="scene-count">{{ item[1] }} 篇</span>
            </div>
          </div>
        </div>
      </div>

      <div class="card recent-works">
        <div class="card-header">
          <h3>📝 最近作品</h3>
          <router-link to="/works" class="more-link">查看全部 →</router-link>
        </div>
        <div class="works-list">
          <div v-if="recentWorks.length === 0" class="empty-text">暂无作品</div>
          <div v-for="work in recentWorks" :key="work.id" class="work-item">
            <div class="work-title">{{ work.title || '无标题' }}</div>
            <div class="work-meta">{{ formatDate(work.created_at) }} · {{ work.scene }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.home-container {
  max-width: 1000px;
  margin: 0 auto;
}

.welcome-section {
  margin-bottom: 40px;
}

.welcome-section h2 {
  font-size: 28px;
  color: var(--neutral-900);
  margin-bottom: 24px;
}

.search-hero {
  background: linear-gradient(135deg, var(--primary-color), var(--secondary-purple));
  border-radius: 16px;
  padding: 48px;
  text-align: center;
  color: var(--white);
  box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.3);
}

.hero-text {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 24px;
}

.hero-input-box {
  background: var(--white);
  border-radius: 12px;
  padding: 8px 8px 8px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  max-width: 640px;
  margin: 0 auto;
  transition: transform 0.2s;
  color: var(--neutral-500);
}

.hero-input {
  border: none;
  background: transparent;
  flex: 1;
  font-size: 16px;
  outline: none;
  color: var(--neutral-900);
}

.start-btn {
  padding: 10px 24px;
  border-radius: 8px;
  font-weight: 600;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--neutral-900);
  margin-bottom: 16px;
}

.quick-scenes-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 48px;
}

.scene-card {
  background: var(--white);
  border-radius: 12px;
  padding: 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid transparent;
  box-shadow: var(--shadow-sm);
}

.scene-card:hover {
  border-color: var(--primary-color);
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.scene-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.scene-name {
  font-weight: 500;
  color: var(--neutral-900);
}

.dashboard-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.more-link {
  font-size: 14px;
  color: var(--primary-color);
  text-decoration: none;
}

/* Stats */
.stats-content {
  padding: 10px 0;
}

.stat-item.big {
  text-align: center;
  margin-bottom: 20px;
}

.stat-value {
  display: block;
  font-size: 48px;
  font-weight: bold;
  color: var(--primary-color);
  line-height: 1;
}

.stat-label {
  font-size: 14px;
  color: var(--neutral-500);
}

.stat-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  padding: 0 10px;
}

.stat-row .label {
  color: var(--neutral-500);
}

.stat-row .value {
  font-weight: bold;
  color: var(--neutral-900);
}

.mt-4 {
  margin-top: 16px;
}

.divider {
  height: 1px;
  background: var(--neutral-200);
  margin: 16px 0;
}

.stat-title-sm {
  font-size: 12px;
  color: var(--neutral-500);
  margin-bottom: 8px;
  padding-left: 10px;
}

.scene-stat-row {
  display: flex;
  justify-content: space-between;
  padding: 6px 10px;
  border-radius: 4px;
  font-size: 14px;
}

.scene-stat-row:hover {
  background: var(--neutral-50);
}

.scene-name {
  color: var(--neutral-700);
}

.scene-count {
  font-weight: 500;
  color: var(--primary-color);
}

.empty-stat {
  text-align: center;
  color: var(--neutral-400);
  font-size: 13px;
  padding: 10px;
}

/* Recent Works */
.works-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.work-item {
  padding: 16px;
  border-radius: 8px;
  background: var(--neutral-50);
  border: 1px solid transparent;
  cursor: pointer;
  transition: background 0.2s;
}

.work-item:hover {
  background: #F3F4F6;
  border-color: var(--neutral-200);
}

.work-title {
  font-weight: 500;
  color: var(--neutral-900);
  margin-bottom: 4px;
}

.work-meta {
  font-size: 12px;
  color: var(--neutral-500);
}

.empty-text {
  color: var(--neutral-500);
  text-align: center;
  padding: 20px;
}
</style>
