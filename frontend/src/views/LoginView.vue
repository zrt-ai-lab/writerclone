<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const isLogin = ref(true)
const username = ref('')
const password = ref('')
const email = ref('')
const loading = ref(false)
const errorMessage = ref('')

const toggleMode = () => {
  isLogin.value = !isLogin.value
  errorMessage.value = ''
}

const handleSubmit = async () => {
  loading.value = true
  errorMessage.value = ''
  
  try {
    if (isLogin.value) {
      const formData = new FormData()
      formData.append('username', username.value)
      formData.append('password', password.value)
      
      const response = await axios.post('/api/v1/auth/token', formData)
      const token = response.data.access_token
      localStorage.setItem('token', token)
      localStorage.setItem('username', username.value)
      router.push('/')
    } else {
      await axios.post('/api/v1/auth/register', {
        email: email.value,
        username: username.value,
        password: password.value
      })
      alert('注册成功，请登录')
      isLogin.value = true
    }
  } catch (error) {
    console.error(error)
    errorMessage.value = error.response?.data?.detail || '操作失败，请检查网络或输入'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-container">
    <div class="auth-card">
      <div class="auth-header">
        <h2>{{ isLogin ? '欢迎回来' : '创建账号' }}</h2>
        <p>笔同 WriteClone - 你的 AI 写作分身</p>
      </div>
      
      <div class="form-group" v-if="!isLogin">
        <label>邮箱</label>
        <input v-model="email" type="email" placeholder="example@mail.com">
      </div>
      
      <div class="form-group">
        <label>用户名</label>
        <input v-model="username" type="text" placeholder="username">
      </div>
      
      <div class="form-group">
        <label>密码</label>
        <input v-model="password" type="password" placeholder="******">
      </div>
      
      <div class="error-msg" v-if="errorMessage">{{ errorMessage }}</div>
      
      <button class="auth-btn" @click="handleSubmit" :disabled="loading">
        {{ loading ? '处理中...' : (isLogin ? '登录' : '注册') }}
      </button>
      
      <div class="toggle-link" @click="toggleMode">
        {{ isLogin ? '没有账号？去注册' : '已有账号？去登录' }}
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-container {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 100%);
}

.auth-card {
  background: white;
  padding: 40px;
  border-radius: 16px;
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 400px;
}

.auth-header {
  text-align: center;
  margin-bottom: 30px;
}

.auth-header h2 {
  margin: 0 0 10px 0;
  color: #111827;
}

.auth-header p {
  margin: 0;
  color: #6b7280;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #374151;
  font-weight: 500;
}

input {
  width: 100%;
  padding: 12px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  box-sizing: border-box;
  font-size: 1rem;
}

.auth-btn {
  width: 100%;
  background: #4f46e5;
  color: white;
  border: none;
  padding: 12px;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  margin-top: 10px;
}

.auth-btn:disabled {
  background: #9ca3af;
}

.toggle-link {
  text-align: center;
  margin-top: 20px;
  color: #4f46e5;
  cursor: pointer;
  font-size: 0.9rem;
}

.error-msg {
  color: #ef4444;
  font-size: 0.9rem;
  margin-bottom: 10px;
  text-align: center;
}
</style>
