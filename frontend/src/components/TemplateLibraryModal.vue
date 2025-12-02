<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'

const emit = defineEmits(['close', 'select-template'])

const templates = ref([])
const loading = ref(true)
const activeTab = ref('system') // 'system' or 'my'

const fetchTemplates = async () => {
  try {
    loading.value = true
    const response = await axios.get('/api/v1/templates')
    templates.value = response.data
  } catch (error) {
    console.error('Failed to fetch templates:', error)
  } finally {
    loading.value = false
  }
}

const systemTemplates = computed(() => templates.value.filter(t => t.user_id === null))
const myTemplates = computed(() => templates.value.filter(t => t.user_id !== null))

const selectTemplate = (template) => {
  emit('select-template', template)
  emit('close')
}

const deleteTemplate = async (id) => {
  if (!confirm('确定要删除这个模板吗？')) return
  try {
    await axios.delete(`/api/v1/templates/${id}`)
    templates.value = templates.value.filter(t => t.id !== id)
  } catch (error) {
    console.error('Failed to delete template:', error)
    alert('删除失败')
  }
}

onMounted(() => {
  fetchTemplates()
})
</script>

<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <div class="modal-header">
        <h3>📋 模板库</h3>
        <button class="close-btn" @click="$emit('close')">&times;</button>
      </div>
      
      <div class="modal-tabs">
        <button 
          :class="{ active: activeTab === 'system' }" 
          @click="activeTab = 'system'"
        >系统模板</button>
        <button 
          :class="{ active: activeTab === 'my' }" 
          @click="activeTab = 'my'"
        >我的模板</button>
      </div>

      <div class="modal-body">
        <div v-if="loading" class="loading-state">
          加载中...
        </div>
        
        <div v-else-if="activeTab === 'system' && systemTemplates.length === 0" class="empty-state">
          暂无系统模板
        </div>

        <div v-else-if="activeTab === 'my' && myTemplates.length === 0" class="empty-state">
          暂无自定义模板
        </div>

        <div v-else class="template-list">
          <div 
            v-for="template in (activeTab === 'system' ? systemTemplates : myTemplates)" 
            :key="template.id" 
            class="template-item"
          >
            <div class="template-info">
              <h4>{{ template.name }}</h4>
              <span class="scene-tag">{{ template.scene }}</span>
              <p>{{ template.description }}</p>
            </div>
            <div class="template-actions">
              <button class="use-btn" @click="selectTemplate(template)">使用</button>
              <button 
                v-if="activeTab === 'my'" 
                class="delete-btn" 
                @click="deleteTemplate(template.id)"
              >删除</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  width: 600px;
  max-width: 90%;
  max-height: 80vh;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.modal-header {
  padding: 16px 24px;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #999;
}

.modal-tabs {
  padding: 0 24px;
  border-bottom: 1px solid #eee;
  display: flex;
  gap: 20px;
}

.modal-tabs button {
  background: none;
  border: none;
  padding: 16px 0;
  font-size: 14px;
  color: #666;
  cursor: pointer;
  border-bottom: 2px solid transparent;
  transition: all 0.2s;
}

.modal-tabs button.active {
  color: var(--primary-color, #6366f1);
  border-bottom-color: var(--primary-color, #6366f1);
  font-weight: 500;
}

.modal-body {
  padding: 24px;
  overflow-y: auto;
  flex: 1;
}

.template-list {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}

.template-item {
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 16px;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  transition: all 0.2s;
}

.template-item:hover {
  border-color: var(--primary-color, #6366f1);
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.template-info h4 {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #333;
}

.scene-tag {
  display: inline-block;
  font-size: 12px;
  color: #666;
  background: #f5f5f5;
  padding: 2px 8px;
  border-radius: 4px;
  margin-bottom: 8px;
}

.template-info p {
  margin: 0;
  font-size: 13px;
  color: #888;
  line-height: 1.4;
}

.template-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-left: 16px;
}

.use-btn {
  background: var(--primary-color, #6366f1);
  color: white;
  border: none;
  padding: 6px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
}

.use-btn:hover {
  opacity: 0.9;
}

.delete-btn {
  background: none;
  border: 1px solid #fee2e2;
  color: #ef4444;
  padding: 6px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
}

.delete-btn:hover {
  background: #fee2e2;
}

.loading-state, .empty-state {
  text-align: center;
  color: #999;
  padding: 40px 0;
}
</style>
