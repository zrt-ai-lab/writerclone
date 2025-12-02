<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()
const username = ref('用户')
const searchQuery = ref('')

onMounted(() => {
  const storedUser = localStorage.getItem('username')
  if (storedUser) {
    username.value = storedUser
  }
})

const menuItems = [
  { name: 'home', path: '/', label: '工作台', icon: '📊' },
  { name: 'workspace', path: '/workspace', label: '开始写作', icon: '✍️' },
  { name: 'works', path: '/works', label: '我的作品', icon: '📁' },
  { name: 'templates', path: '/templates', label: '排版模版', icon: '📋' },
  { name: 'style-profile', path: '/style-profile', label: '风格档案', icon: '📈' },
  { name: 'style-training', path: '/style-training', label: '风格训练', icon: '🎨' },
]

const navigate = (path) => {
  router.push(path)
}

const logout = () => {
  if (confirm('确定要退出登录吗？')) {
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    router.push('/login')
  }
}

const handleSearch = () => {
  if (searchQuery.value.trim()) {
    router.push({ path: '/works', query: { q: searchQuery.value } })
  }
}

const handleNotification = () => {
  alert('暂无新通知')
}

const showContactModal = ref(false)
</script>

<template>
  <div class="layout-container">
    <!-- Sidebar -->
    <aside class="sidebar">
      <div class="brand">
        <span class="brand-logo">🖊️</span>
        <span class="brand-name">笔同</span>
      </div>
      
      <nav class="nav-menu">
        <div 
          v-for="item in menuItems" 
          :key="item.name"
          class="nav-item"
          :class="{ active: route.path === item.path }"
          @click="navigate(item.path)"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span class="nav-label">{{ item.label }}</span>
        </div>
      </nav>
      
      <div class="sidebar-footer">
        <div class="contact-author" @click="showContactModal = true">
          <img src="/zrt.png" alt="Author" class="author-avatar">
          <span class="contact-title">联系作者</span>
        </div>
      </div>
    </aside>

    <!-- Contact Modal -->
    <div v-if="showContactModal" class="modal-overlay" @click="showContactModal = false">
      <div class="contact-modal" @click.stop>
        <h3>扫码联系作者</h3>
        <img src="/vx.png" alt="微信二维码" class="modal-qr">
        <p>感谢您的支持！</p>
        <button class="close-btn" @click="showContactModal = false">关闭</button>
      </div>
    </div>

    <!-- Main Content -->
    <div class="main-content">
      <!-- Top Header -->
      <header class="top-header">
        <div class="header-left">
          <h2>{{ menuItems.find(i => i.path === route.path)?.label || 'WriteClone' }}</h2>
        </div>
        <div class="header-right">
          <div class="search-bar">
            <span>🔍</span>
            <input type="text" v-model="searchQuery" placeholder="全局关键字检索..." @keyup.enter="handleSearch" />
          </div>
          <div class="notification-btn" @click="handleNotification">🔔</div>
          <div class="user-profile">
            <span class="avatar">👤</span>
            <span class="username">{{ username }}</span>
            <span class="logout-btn" @click="logout" title="退出登录">🚪</span>
          </div>
        </div>
      </header>

      <!-- Page Content -->
      <div class="content-area">
        <router-view />
      </div>
    </div>
  </div>
</template>

<style scoped>
.layout-container {
  display: flex;
  height: 100vh;
  background-color: #f3f4f6;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
}

/* Sidebar */
.sidebar {
  width: 240px;
  background-color: white;
  border-right: 1px solid #e5e7eb;
  display: flex;
  flex-direction: column;
  padding: 20px;
  flex-shrink: 0;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 1.5rem;
  font-weight: bold;
  color: #4f46e5;
  margin-bottom: 40px;
  padding-left: 10px;
}

.nav-menu {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 8px;
  cursor: pointer;
  color: #4b5563;
  transition: all 0.2s;
}

.nav-item:hover {
  background-color: #f3f4f6;
  color: #111827;
}

.nav-item.active {
  background-color: #eef2ff;
  color: #4f46e5;
  font-weight: 500;
}

.nav-icon {
  font-size: 1.2rem;
}

.sidebar-footer {
  margin-top: auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.logout-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 8px;
  cursor: pointer;
  color: var(--neutral-500);
  transition: all 0.2s;
}

.logout-item:hover {
  background-color: var(--neutral-50);
  color: var(--danger);
}

.contact-author {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #f9fafb;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.2s;
}

.contact-author:hover {
  background: #f3f4f6;
  border-color: #d1d5db;
}

.author-avatar {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  object-fit: cover;
}

.contact-title {
  font-size: 1rem;
  font-weight: 600;
  color: #374151;
  margin-left: 10px;
}

/* Modal */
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
  z-index: 2000;
  backdrop-filter: blur(4px);
}

.contact-modal {
  background: white;
  padding: 30px;
  border-radius: 16px;
  text-align: center;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
  width: 300px;
}

.contact-modal h3 {
  margin-top: 0;
  margin-bottom: 20px;
  color: #1f2937;
}

.modal-qr {
  width: 200px;
  height: 200px;
  border-radius: 8px;
  margin-bottom: 16px;
}

.close-btn {
  background: #f3f4f6;
  border: none;
  padding: 8px 24px;
  border-radius: 6px;
  cursor: pointer;
  color: #4b5563;
  font-weight: 500;
  margin-top: 10px;
}

.close-btn:hover {
  background: #e5e7eb;
}

/* Main Content */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.top-header {
  height: 64px;
  background-color: white;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30px;
}

.header-left h2 {
  font-size: 1.25rem;
  color: #111827;
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.search-bar {
  display: flex;
  align-items: center;
  background-color: #f9fafb;
  padding: 8px 16px;
  border-radius: 20px;
  border: 1px solid #e5e7eb;
}

.search-bar input {
  border: none;
  background: transparent;
  outline: none;
  margin-left: 8px;
  font-size: 0.9rem;
  width: 150px;
}

.notification-btn {
  font-size: 1.2rem;
  cursor: pointer;
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: 20px;
  background-color: #f9fafb;
  border: 1px solid #e5e7eb;
}

.logout-btn {
  margin-left: 8px;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  transition: background 0.2s;
}

.logout-btn:hover {
  background-color: #fee2e2;
}

.avatar {
  font-size: 1.2rem;
  background-color: #eef2ff;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
}

.username {
  font-weight: 500;
  color: #374151;
}

/* Content Area */
.content-area {
  flex: 1;
  overflow-y: auto;
  padding: 30px;
}

/* Transitions */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
