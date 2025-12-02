<script setup>
import { ref, onMounted, computed, nextTick } from 'vue'
import axios from 'axios'
import { useRouter, useRoute } from 'vue-router'
import { marked } from 'marked'
import html2canvas from 'html2canvas'
import TemplateLibraryModal from '@/components/TemplateLibraryModal.vue'

const router = useRouter()
const route = useRoute()
const styles = ref([]) // List of styles
const selectedStyleId = ref(null) // Selected Style ID
const showTemplateModal = ref(false)
const generationLoading = ref(false)
const currentStatus = ref('')
const selectedTemplateId = ref(null)
const selectedTemplateName = ref(null)

const isBrainstormingTopic = ref(false)
const isBrainstormingPoints = ref(false)
const showBrainstormModal = ref(false)
const brainstormField = ref('')
const brainstormInstruction = ref('')
const brainstormInputRef = ref(null)
const popoverStyle = ref({})

// Form Inputs
const sceneType = ref('朋友圈')
const topic = ref('')
const keyPoints = ref('')
const mood = ref('reflective')
const lengthPreference = ref(300) // Default to number
const targetAudience = ref('大众')
const contentFormat = ref('纯文本')
const emojiIntensity = ref('auto')
const useImages = ref(false) // Deprecated in UI, but keeping ref for now or replacing logic
const enableImageGen = ref(false)
const enableVideoGen = ref(false)

// Media Config Refs
const imageCount = ref(1)
const imageSize = ref('1:1')
const imageStyle = ref('photography') // Using 'style' or 'layout' concept
const videoDuration = ref(5)
const videoAspectRatio = ref('480x320')

const generatedContent = ref([])
const isEditing = ref(false)
const editedContent = ref('')
const isPreviewMode = ref(true) // Toggle for HTML preview vs code
const previewFrame = ref(null) // Ref for iframe

const sceneOptions = ['朋友圈', '小红书', '公众号', '微博', '工作汇报', '邮件', '沟通话术', '自定义']
const moodOptions = [
  { label: '走心', value: 'reflective' },
  { label: '轻松', value: 'energetic' },
  { label: '专业', value: 'professional' },
  { label: '种草', value: 'recommendation' },
  { label: '幽默', value: 'humorous' },
  { label: '犀利', value: 'sharp' },
  { label: '温暖', value: 'warm' },
  { label: '悬疑', value: 'suspenseful' },
  { label: '鸡汤', value: 'inspirational' },
  { label: '叙事', value: 'narrative' },
  { label: '评论', value: 'critical' },
  { label: '激情', value: 'passionate' },
  { label: '沉稳', value: 'calm' },
  { label: '讽刺', value: 'satirical' },
  { label: '治愈', value: 'healing' }
]
const lengthOptions = [
  { label: '微头条 (<100字)', value: 100 },
  { label: '微博短文 (~140字)', value: 140 },
  { label: '短文 (~300字)', value: 300 },
  { label: '短视频脚本 (300-500字)', value: 500 },
  { label: '中篇 (800-1500字)', value: 1000 },
  { label: '标准文章 (~2000字)', value: 2000 },
  { label: '中长篇 (~2500字)', value: 2500 },
  { label: '深度长文 (3000+字)', value: 3500 },
  { label: '书籍章节 (~5000字)', value: 5000 },
  { label: '学术论文 (~8000字)', value: 8000 }
]
const audienceOptions = [
  '大众', '学生', '职场人', '家庭主妇', '专业人士', '投资者',
  '创业者', '程序员', '二次元', '宝妈', '退休老人', 'Z世代',
  '极客', '艺术爱好者', '健身达人', '美食家', '旅行者', '科技发烧友'
]
const formatOptions = [
  '纯文本', 'Markdown', 'HTML', '小红书卡片', '知识卡片', '邮件格式',
  '脚本格式', '诗歌', '歌词', '新闻稿', '论文结构',
  '演讲稿', '对话形式', '列表清单', 'JSON'
]
const emojiOptions = [
  { label: '自动', value: 'auto' },
  { label: '不使用', value: 'none' },
  { label: '少量', value: 'low' },
  { label: '适量', value: 'medium' },
  { label: '大量', value: 'high' }
]

// Media Options
const imageSizeOptions = [
  { label: '正方形 (1:1)', value: '1:1' },
  { label: '横屏 (4:3)', value: '4:3' },
  { label: '宽屏 (16:9)', value: '16:9' },
  { label: '竖屏 (3:4)', value: '3:4' },
  { label: '手机屏 (9:16)', value: '9:16' }
]

const imageStyleOptions = [
  { label: '默认', value: 'photography' },
  { label: '特写', value: 'close-up' },
  { label: '全景', value: 'wide shot' },
  { label: '极简', value: 'minimalist' },
  { label: '插画', value: 'illustration' }
]

const videoDurationOptions = [
  { label: '5秒', value: 5 },
  { label: '10秒', value: 10 }
]

const videoRatioOptions = [
  { label: '480x320 (默认)', value: '480x320' },
  { label: '320x480 (竖屏)', value: '320x480' },
  { label: '832x480 (16:9)', value: '832x480' },
  { label: '480x832 (9:16)', value: '480x832' },
  { label: '512x512 (1:1)', value: '512x512' }
]

onMounted(async () => {
  // Handle query params
  if (route.query.scene) {
    const scene = decodeURIComponent(route.query.scene)
    if (sceneOptions.includes(scene)) {
      sceneType.value = scene
    }
  }
  if (route.query.topic) {
    topic.value = decodeURIComponent(route.query.topic)
  }

  try {
    const response = await axios.get('/api/v1/styles')
    styles.value = response.data
    if (styles.value.length > 0) {
      selectedStyleId.value = styles.value[0].id // Default to most recent
    } else {
      alert('请先创建至少一个风格档案！')
      router.push('/style-training')
    }
  } catch (error) {
    console.error('Failed to fetch styles', error)
  }
})

const generate = async () => {
  if (!selectedStyleId.value) {
     alert('请选择一个写作风格')
     return
  }
  if (!topic.value.trim()) {
    alert('请输入主题')
    return
  }
  
  try {
    generationLoading.value = true
    currentStatus.value = ''
    generatedContent.value = [{ name: "生成中...", content: "" }]
    isEditing.value = false
    
    // Parse word count
    let wordCount = parseInt(lengthPreference.value) || 300

    const token = localStorage.getItem('token')
    const response = await fetch('/api/v1/generate-stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        style_id: selectedStyleId.value, // Pass ID instead of full profile
        template_id: selectedTemplateId.value, // Pass template ID
        scene_type: sceneType.value,
        topic: topic.value,
        key_points: keyPoints.value,
        mood: mood.value,
        word_count: wordCount,
        target_audience: targetAudience.value,
        content_format: contentFormat.value,
        emoji_intensity: emojiIntensity.value,
        media_config: {
          images: enableImageGen.value,
          video: enableVideoGen.value,
          image_options: enableImageGen.value ? {
             count: imageCount.value,
             size: imageSize.value,
             style: imageStyle.value
          } : null,
          video_options: enableVideoGen.value ? {
             duration: videoDuration.value,
             aspect_ratio: videoAspectRatio.value
          } : null
        }
      })
    })

    if (!response.ok) {
      throw new Error('Network response was not ok')
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      
      const chunk = decoder.decode(value, { stream: true })
      buffer += chunk
      
      // Process lines
      const lines = buffer.split('\n\n')
      buffer = lines.pop() // Keep last incomplete chunk
      
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const jsonStr = line.slice(6)
          try {
            const data = JSON.parse(jsonStr)
            
            if (data.type === 'text') {
              generatedContent.value[0].content += data.content
            } else if (data.type === 'replace_full') {
              generatedContent.value[0].content = data.content
            } else if (data.type === 'image_insertion') {
               currentStatus.value = '' 
               generatedContent.value[0].name = "生成结果"
               
               let replacement = ''
               // Check if content format is HTML-like (includes cards)
               if (['HTML', '小红书卡片', '知识卡片'].includes(contentFormat.value)) {
                   replacement = `\n<img src="${data.url}" alt="${data.prompt}" style="max-width:100%; height:auto; border-radius: 8px; display:block; margin: 20px auto;">\n`
               } else {
                   replacement = `\n![${data.prompt}](${data.url})\n`
               }
               
               const content = generatedContent.value[0].content
               
               // Replace the first occurrence of placeholder or [IMG] or dummy img
               const divPlaceholderRegex = /<div[^>]*class=["']ai-image-placeholder["'][^>]*>.*?<\/div>/i
               const imgPlaceholderRegex = /<img[^>]+src=["'](about:blank|placeholder[^"']*)["'][^>]*>/i
               
               if (divPlaceholderRegex.test(content)) {
                  generatedContent.value[0].content = content.replace(divPlaceholderRegex, replacement)
               } else if (imgPlaceholderRegex.test(content)) {
                  // For img tag, we want to replace the WHOLE tag with our new tag, or just update src?
                  // Our replacement is a full <img> tag or markdown.
                  // If it's HTML mode, replacement is <img ...>. So replacing the whole tag is fine.
                  generatedContent.value[0].content = content.replace(imgPlaceholderRegex, replacement)
               } else if (content.includes('[IMG]')) {
                  generatedContent.value[0].content = content.replace('[IMG]', replacement)
               } else {
                  // Fallback: Append to end if no marker found
                  generatedContent.value[0].content += `\n\n${replacement}`
               }
            } else if (data.type === 'media') {
               currentStatus.value = '' // Clear status on media arrival
               generatedContent.value[0].name = "生成结果"
               if (data.media_type === 'video') {
                  generatedContent.value[0].content += `\n\n<video controls width='100%' src='${data.url}'></video>`
               }
            } else if (data.type === 'status') {
               console.log("Status:", data.message)
               currentStatus.value = data.message
               generatedContent.value[0].name = data.message
               
               // Auto-scroll to bottom when status updates
               await nextTick()
               const resultContainer = document.querySelector('.result-panel') || document.querySelector('.results-panel')
               if (resultContainer) {
                 resultContainer.scrollTop = resultContainer.scrollHeight
               }
            } else if (data.type === 'error') {
               generatedContent.value[0].content += `\n\n**Error:** ${data.message}`
               currentStatus.value = ''
            } else if (data.type === 'done') {
               generatedContent.value[0].name = "生成结果"
               currentStatus.value = ''
            }
          } catch (e) {
            console.error("Error parsing SSE data", e)
          }
        }
      }
    }

  } catch (error) {
    console.error('Generation failed:', error)
    alert('内容生成失败，请重试')
  } finally {
    generationLoading.value = false
    if (generatedContent.value[0].name === "生成中...") {
        generatedContent.value[0].name = "生成结果"
    }
  }
}

const handleStreamResponse = async (response, onTextChunk, onDone) => {
  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    
    const chunk = decoder.decode(value, { stream: true })
    buffer += chunk
    
    const lines = buffer.split('\n\n')
    buffer = lines.pop()
    
    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const jsonStr = line.slice(6)
        try {
          const data = JSON.parse(jsonStr)
          if (data.type === 'text') {
            onTextChunk(data.content)
          } else if (data.type === 'done') {
             // Done signal
          }
        } catch (e) {
          console.error("Error parsing SSE data", e)
        }
      }
    }
  }
  if (onDone) onDone()
}

const formatContent = async () => {
  if (generatedContent.value.length === 0) return
  
  const contentToFormat = isEditing.value ? editedContent.value : generatedContent.value[0].content
  // Backup original content
  const originalContent = contentToFormat
  
  // Clear current content area for streaming
  if (isEditing.value) {
    editedContent.value = ''
  } else {
    generatedContent.value[0].content = ''
  }

  try {
    currentStatus.value = '正在智能排版...'
    const token = localStorage.getItem('token')
    
    const response = await fetch('/api/v1/format-stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        content: contentToFormat,
        template_id: selectedTemplateId.value 
      })
    })

    if (!response.ok) throw new Error('Network response was not ok')

    await handleStreamResponse(response, (text) => {
      if (isEditing.value) {
        editedContent.value += text
      } else {
        generatedContent.value[0].content += text
      }
    }, () => {
      currentStatus.value = ''
    })

  } catch (error) {
    console.error('Format failed', error)
    alert('智能排版失败')
    // Restore original on error
    if (isEditing.value) {
      editedContent.value = originalContent
    } else {
      generatedContent.value[0].content = originalContent
    }
    currentStatus.value = ''
  }
}

const refineInstruction = ref('')
const showRefineInput = ref(false)

const toggleRefine = () => {
  showRefineInput.value = !showRefineInput.value
  if (showRefineInput.value) {
    nextTick(() => {
      document.querySelector('.refine-input')?.focus()
    })
  }
}

const refineContent = async () => {
  if (generatedContent.value.length === 0) return
  
  // If input is not shown, show it first
  if (!showRefineInput.value && !refineInstruction.value) {
     showRefineInput.value = true
     return
  }

  const instruction = refineInstruction.value || "使其更符合我的写作风格"

  // Auto-save edit before refining if currently editing
  if (isEditing.value) {
    generatedContent.value[0].content = editedContent.value
    // We can keep isEditing true to stream directly into the editor, 
    // or set it false to stream into view mode.
    // Let's stream into editor if editing, or view if not.
  }

  const contentToRefine = isEditing.value ? editedContent.value : generatedContent.value[0].content
  const originalContent = contentToRefine
  
  if (isEditing.value) {
    editedContent.value = ''
  } else {
    generatedContent.value[0].content = ''
  }
  
  if (isEditing.value) {
    editedContent.value = ''
  } else {
    generatedContent.value[0].content = ''
  }

  try {
    currentStatus.value = '正在润色优化...'
    const token = localStorage.getItem('token')
    
    const response = await fetch('/api/v1/refine-stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        content: contentToRefine,
        instruction: instruction,
        style_id: selectedStyleId.value
      })
    })

    if (!response.ok) throw new Error('Network response was not ok')

    await handleStreamResponse(response, (text) => {
      if (isEditing.value) {
        editedContent.value += text
      } else {
        generatedContent.value[0].content += text
      }
    }, () => {
      currentStatus.value = ''
    })

  } catch (error) {
    console.error('Refine failed', error)
    alert('润色失败')
    if (isEditing.value) {
      editedContent.value = originalContent
    } else {
      generatedContent.value[0].content = originalContent
    }
    currentStatus.value = ''
  }
}

const copyContent = (text) => {
  navigator.clipboard.writeText(text).then(() => {
    alert('已复制到剪贴板')
  })
}

const saveWork = async (content) => {
  if (!content) return
  try {
    await axios.post('/api/v1/works', {
      title: topic.value || '无标题作品',
      content: content,
      scene: sceneType.value
    })
    alert('保存成功！')
  } catch (error) {
    console.error('Save failed:', error)
    alert('保存失败，请重试')
  }
}

const saveCurrent = () => {
  if (generatedContent.value.length > 0) {
    // Save edited content if editing, else original
    const contentToSave = isEditing.value ? editedContent.value : generatedContent.value[0].content
    saveWork(contentToSave)
  } else {
    alert('暂无内容可保存')
  }
}

const startEditing = () => {
  if (generatedContent.value.length > 0) {
    editedContent.value = generatedContent.value[0].content
    isEditing.value = true
  }
}

const finishEditing = () => {
  if (generatedContent.value.length > 0) {
    generatedContent.value[0].content = editedContent.value
  }
  isEditing.value = false
}

const isHtmlContent = computed(() => {
  if (generatedContent.value.length > 0) {
    const content = generatedContent.value[0].content
    // Check for HTML doctype or root tag, OR if format is explicitly set
    return ['HTML', '小红书卡片', '知识卡片'].includes(contentFormat.value) || 
           content.includes('<!DOCTYPE html>') || 
           content.includes('<html')
  }
  return false
})

const renderedContent = computed(() => {
  if (generatedContent.value.length > 0) {
    const rawContent = generatedContent.value[0].content
    return marked.parse(rawContent)
  }
  return ''
})

const cleanHtml = (content) => {
  if (!content) return ''
  // Remove markdown code blocks (```html ... ```) if present
  return content.replace(/```html\s*/gi, '').replace(/```\s*$/g, '')
}

const onSelectTemplate = (template) => {
  selectedTemplateId.value = template.id
  selectedTemplateName.value = template.name
  
  // Fill form with template data
  if (template.scene) sceneType.value = template.scene
  
  if (template.parameters) {
    if (template.parameters.mood) mood.value = template.parameters.mood
    if (template.parameters.length) {
       // Handle legacy template string values if any
       if (template.parameters.length === 'short') lengthPreference.value = 300
       else if (template.parameters.length === 'medium') lengthPreference.value = 1000
       else if (template.parameters.length === 'long') lengthPreference.value = 2000
       else if (template.parameters.length === 'article') lengthPreference.value = 4000
       else lengthPreference.value = parseInt(template.parameters.length) || 300
    }
    if (template.parameters.audience) targetAudience.value = template.parameters.audience
    if (template.parameters.format) contentFormat.value = template.parameters.format
    if (template.parameters.emoji) emojiIntensity.value = template.parameters.emoji
  }
  
  // Fill structure/content into keyPoints
  if (template.structure) {
      keyPoints.value = `【模板大纲】\n${template.structure}\n\n【补充信息】\n`
  }
}

const clearTemplate = () => {
  selectedTemplateId.value = null
  selectedTemplateName.value = null
}

const brainstorm = (field, event) => {
  if (!selectedStyleId.value) {
     alert('请先选择写作风格，以便生成更符合你调性的建议')
     return
  }
  brainstormField.value = field
  brainstormInstruction.value = ''
  
  // Calculate position
  if (event) {
    const btn = event.target.closest('button')
    if (btn) {
      const rect = btn.getBoundingClientRect()
      // Basic positioning: below the button, aligned left, plus scroll offset
      const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
      
      let top = rect.bottom + 8 + scrollTop
      let left = rect.left
      
      // Simple boundary check assuming width 320px
      if (left + 320 > window.innerWidth) {
          left = window.innerWidth - 330
      }
      
      popoverStyle.value = {
          top: `${top}px`,
          left: `${left}px`,
          position: 'absolute'
      }
    }
  }
  
  showBrainstormModal.value = true
  nextTick(() => {
    if (brainstormInputRef.value) {
      brainstormInputRef.value.focus()
    }
  })
}

const executeBrainstorm = async () => {
  if (!brainstormInstruction.value.trim()) return
  
  showBrainstormModal.value = false
  const field = brainstormField.value
  const loadingRef = field === 'topic' ? isBrainstormingTopic : isBrainstormingPoints
  const inputRef = field === 'topic' ? topic : keyPoints
  
  try {
    loadingRef.value = true
    const token = localStorage.getItem('token')
    const response = await axios.post('/api/v1/brainstorm', {
      field: field,
      current_input: inputRef.value,
      instruction: brainstormInstruction.value,
      scene: sceneType.value,
      style_id: selectedStyleId.value
    }, {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    
    if (response.data.suggestion) {
      inputRef.value = response.data.suggestion
    }
  } catch (error) {
    console.error('Brainstorm failed', error)
    alert('灵感生成失败')
  } finally {
    loadingRef.value = false
  }
}

const downloadHtml = () => {
  if (generatedContent.value.length === 0) return
  const content = generatedContent.value[0].content
  const blob = new Blob([content], { type: 'text/html' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `writer-clone-${Date.now()}.html`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

const downloadImage = async () => {
  // Safe mode: Open in new window to avoid any CSS pollution or JS conflict
  if (generatedContent.value.length === 0) return
  
  const rawContent = generatedContent.value[0].content
  // Ensure we strip markdown code blocks
  const content = cleanHtml(rawContent)
  
  const win = window.open('', '_blank')
  if (win) {
    win.document.write(content)
    win.document.close()
    // Add a small script to help user (optional, non-intrusive)
    // const script = win.document.createElement('script')
    // script.textContent = `console.log('Ready for print/screenshot')`
    // win.document.body.appendChild(script)
  } else {
    alert('请允许弹出窗口以导出内容')
  }
}
</script>

<template>
  <div class="workspace-container">
    <div class="toolbar">
      <div class="tool-left">
        <span class="brand">🖊️ 笔同</span>
      </div>
      <div class="tool-right">
        <button class="tool-btn" @click="saveCurrent">📁 保存</button>
        <button class="tool-btn" @click="alert('撤销功能开发中')">↩️ 撤销</button>
        <button class="tool-btn" :class="{ 'active-template': selectedTemplateId }" @click="showTemplateModal = true">
          📋 {{ selectedTemplateName ? `模板: ${selectedTemplateName}` : '选择模板' }}
        </button>
        <button v-if="selectedTemplateId" class="clear-btn" @click="clearTemplate" title="清除模板">✕</button>
      </div>
    </div>

    <div class="workspace-grid">
      <!-- Left Column: Input & Configuration -->
      <div class="left-column">
        <div class="input-card">
          <h3>📍 创作内容</h3>
          <div class="form-group">
            <div class="label-row">
              <label>主题/关键词</label>
              <button class="brainstorm-btn" @click="brainstorm('topic', $event)" :disabled="isBrainstormingTopic">
                {{ isBrainstormingTopic ? 'Thinking...' : '💡 帮我想' }}
              </button>
            </div>
            <input v-model="topic" type="text" placeholder="分享今天去的网红咖啡馆...">
          </div>
          <div class="form-group">
            <div class="label-row">
               <label>核心要点</label>
               <button class="brainstorm-btn" @click="brainstorm('key_points', $event)" :disabled="isBrainstormingPoints">
                {{ isBrainstormingPoints ? 'Writing...' : '✨ 帮我扩写' }}
              </button>
            </div>
            <textarea v-model="keyPoints" rows="3" placeholder="环境超级好，拍了很多照片..."></textarea>
          </div>

          <!-- Configuration Section inside Left Column -->
          <div class="config-section">
             <!-- New Style Selection Row -->
            <div class="config-row" style="margin-bottom: 15px; border-bottom: 1px dashed var(--neutral-200); padding-bottom: 15px;">
               <div class="config-item">
                <label>写作风格</label>
                <select v-model="selectedStyleId" class="config-select">
                  <option v-for="s in styles" :key="s.id" :value="s.id">{{ s.name }}</option>
                </select>
              </div>
            </div>

            <div class="config-row">
              <div class="config-item">
                <label>场景</label>
                <select v-model="sceneType" class="config-select">
                  <option v-for="opt in sceneOptions" :key="opt" :value="opt">{{ opt }}</option>
                </select>
              </div>
              <div class="config-item">
                <label>调性</label>
                <select v-model="mood" class="config-select">
                  <option v-for="opt in moodOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
                </select>
              </div>
            </div>

            <div class="config-row">
              <div class="config-item">
                <label>字数 (可输入)</label>
                <div class="input-with-datalist">
                  <input 
                    v-model="lengthPreference" 
                    list="length-options-list" 
                    class="config-select" 
                    type="number"
                    placeholder="输入或选择字数"
                  >
                  <datalist id="length-options-list">
                    <option v-for="opt in lengthOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
                  </datalist>
                </div>
              </div>
              <div class="config-item">
                <label>受众</label>
                <select v-model="targetAudience" class="config-select">
                  <option v-for="opt in audienceOptions" :key="opt" :value="opt">{{ opt }}</option>
                </select>
              </div>
            </div>

             <div class="config-row">
              <div class="config-item">
                <label>格式</label>
                <select v-model="contentFormat" class="config-select">
                  <option v-for="opt in formatOptions" :key="opt" :value="opt">{{ opt }}</option>
                </select>
              </div>
              <div class="config-item">
                <label>Emoji 浓度</label>
                <select v-model="emojiIntensity" class="config-select">
                  <option v-for="opt in emojiOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
                </select>
              </div>
            </div>

            <div class="config-row media-config" style="margin-top: 15px; border-top: 1px dashed var(--neutral-200); padding-top: 15px;">
              <label class="config-section-label">多媒体生成</label>
              
              <!-- Image Settings -->
              <div class="media-group">
                <div class="config-item">
                  <label class="checkbox-label">
                    <input type="checkbox" v-model="enableImageGen">
                    <span>🖼️ 生成配图</span>
                  </label>
                </div>
                
                <div v-if="enableImageGen" class="media-sub-options">
                   <div class="sub-option-row">
                      <label>数量</label>
                      <input 
                        type="number" 
                        v-model="imageCount" 
                        class="mini-select" 
                        min="1" 
                        max="10"
                        placeholder="1"
                        @change="if(imageCount < 1) imageCount = 1; if(imageCount > 10) imageCount = 10;"
                      >
                   </div>
                   <div class="sub-option-row">
                      <label>尺寸</label>
                      <select v-model="imageSize" class="mini-select">
                        <option v-for="opt in imageSizeOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
                      </select>
                   </div>
                   <div class="sub-option-row">
                      <label>布局/风格</label>
                      <select v-model="imageStyle" class="mini-select">
                        <option v-for="opt in imageStyleOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
                      </select>
                   </div>
                </div>
              </div>

              <!-- Video Settings -->
              <div class="media-group">
                <div class="config-item">
                  <label class="checkbox-label">
                    <input type="checkbox" v-model="enableVideoGen">
                    <span>🎥 生成视频</span>
                  </label>
                </div>

                <div v-if="enableVideoGen" class="media-sub-options">
                   <div class="sub-option-row">
                      <label>时长</label>
                      <select v-model="videoDuration" class="mini-select">
                         <option v-for="opt in videoDurationOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
                      </select>
                   </div>
                   <div class="sub-option-row">
                      <label>分辨率</label>
                      <select v-model="videoAspectRatio" class="mini-select" style="width: 140px;">
                        <option v-for="opt in videoRatioOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
                      </select>
                   </div>
                </div>
              </div>

            </div>
          </div>
          
          <div class="generate-action">
            <button 
              class="generate-btn" 
              @click="generate" 
              :disabled="generationLoading || !topic.trim()"
            >
              <span v-if="generationLoading" class="loader"></span>
              {{ generationLoading ? 'AI 正在构思...' : '✨ 开始生成' }}
            </button>
          </div>
        </div>
      </div>

      <!-- Right Panel: Results -->
      <div class="results-panel">
        <div v-if="generatedContent.length === 0" class="empty-results">
          ✨ 填写左侧内容，点击生成<br>你的专属文案将在这里出现
        </div>
        
        <div v-else class="results-list">
          <div class="result-item single-result">
            <div class="result-item-header">
              <span class="version-name">
                <span v-if="currentStatus" class="loader-mini"></span>
                {{ generatedContent[0].name }}
              </span>
              <div class="header-btns">
                 <button 
                   v-if="isHtmlContent && !isEditing" 
                   class="toggle-btn" 
                   @click="isPreviewMode = !isPreviewMode"
                 >
                    {{ isPreviewMode ? '📝 查看源码' : '👀 预览效果' }}
                 </button>
                 <button class="use-btn" @click="saveCurrent">💾 保存到作品库</button>
              </div>
            </div>
            
            <div class="result-content-area">
              <!-- Editing Mode -->
              <textarea 
                v-if="isEditing" 
                v-model="editedContent" 
                class="edit-textarea"
                rows="15"
              ></textarea>

              <!-- View Mode -->
              <template v-else>
                <!-- HTML Preview Mode (Includes Cards & Auto-detected HTML) -->
                <div v-if="isHtmlContent" class="html-container">
                   <iframe 
                     v-if="isPreviewMode"
                     ref="previewFrame"
                     class="html-preview-frame"
                     :srcdoc="cleanHtml(generatedContent[0].content)"
                     sandbox="allow-same-origin allow-scripts"
                   ></iframe>
                   <textarea 
                     v-else
                     readonly
                     class="code-view"
                     :value="generatedContent[0].content"
                   ></textarea>
                </div>

                <!-- Markdown/Text Mode -->
                <div 
                  v-else 
                  class="result-text markdown-body" 
                  v-html="renderedContent"
                ></div>
              </template>

              <div v-if="currentStatus" class="status-indicator">
                <span class="loader-small"></span> {{ currentStatus }}
              </div>
            </div>

            <div class="result-actions">
              <button @click="copyContent(isEditing ? editedContent : generatedContent[0].content)">📋 复制全文</button>
              <button v-if="isHtmlContent" @click="downloadHtml">📥 导出HTML</button>
              <button v-if="isHtmlContent" @click="downloadImage">� 新窗口预览</button>
              <button @click="formatContent" title="AI智能优化排版" v-if="!isHtmlContent">✨ 智能排版</button>
              <button @click="toggleRefine" :class="{ 'active': showRefineInput }" title="AI风格润色">🎨 风格润色</button>
              <button @click="startEditing" v-if="!isEditing">✏️ 编辑</button>
              <button @click="finishEditing" v-if="isEditing">✅ 完成编辑</button>
            </div>
            
            <!-- Refine Input Bar -->
            <div v-if="showRefineInput" class="refine-bar">
               <input 
                 v-model="refineInstruction" 
                 class="refine-input" 
                 placeholder="输入润色要求 (例如: 更幽默一点 / 增加一些emoji)..." 
                 @keyup.enter="refineContent"
               />
               <button @click="refineContent" class="btn-primary-sm">🚀 开始生成</button>
            </div>

          </div>
        </div>
      </div>
    </div>
  </div>

  <TemplateLibraryModal 
    v-if="showTemplateModal" 
    @close="showTemplateModal = false"
    @select-template="onSelectTemplate"
  />

  <!-- Brainstorm Popover -->
  <Teleport to="body">
    <div v-if="showBrainstormModal" class="brainstorm-popover-overlay" @click="showBrainstormModal = false">
      <div 
        class="brainstorm-popover" 
        :style="popoverStyle"
        @click.stop
      >
        <div class="popover-header">
          <h4>💡 {{ brainstormField === 'topic' ? '帮我想个主题' : '帮我扩充要点' }}</h4>
          <button class="close-btn-icon" @click="showBrainstormModal = false">✕</button>
        </div>
        <div class="popover-body">
          <textarea 
            ref="brainstormInputRef"
            v-model="brainstormInstruction" 
            class="brainstorm-textarea" 
            :placeholder="brainstormField === 'topic' ? '例如：关于周末露营...' : '例如：强调环境很美...'"
            rows="3"
            @keyup.ctrl.enter="executeBrainstorm"
          ></textarea>
          <div class="popover-footer">
            <button class="btn-primary-sm" @click="executeBrainstorm" :disabled="!brainstormInstruction.trim()">✨ 生成</button>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
/* Same styles as before */
.workspace-container {
  height: calc(100vh - 84px); /* Header height + padding */
  display: flex;
  flex-direction: column;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 24px;
  background: var(--white);
  border-radius: var(--radius-lg);
  margin-bottom: 20px;
  box-shadow: var(--shadow-sm);
}

.brand {
  font-weight: bold;
  color: var(--primary-color);
  font-size: 16px;
}

.tool-btn {
  background: transparent;
  border: 1px solid var(--neutral-200);
  padding: 8px 16px;
  border-radius: var(--radius-md);
  margin-left: 12px;
  cursor: pointer;
  color: var(--neutral-500);
  font-size: 14px;
  transition: all 0.2s;
}

.tool-btn:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.tool-btn.active-template {
  background-color: #e0e7ff;
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.clear-btn {
  background: transparent;
  border: none;
  color: var(--neutral-400);
  cursor: pointer;
  font-size: 14px;
  margin-left: 4px;
  padding: 4px;
}

.clear-btn:hover {
  color: #ef4444;
}

.tool-btn.primary {
  background: var(--primary-color);
  color: var(--white);
  border-color: var(--primary-color);
}

.tool-btn.primary:hover {
  background: var(--primary-hover);
}

.workspace-grid {
  display: grid;
  grid-template-columns: 450px 1fr;
  gap: 24px;
  flex: 1;
  min-height: 0;
}

/* Left Column Styles */
.left-column {
  display: flex;
  flex-direction: column;
  overflow-y: auto;
}

.input-card {
  background: var(--white);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-sm);
  /* Use flex: 1 to fill container but allow expansion */
  flex: 1; 
  display: flex;
  flex-direction: column;
}

.input-card h3 {
  margin-top: 0;
  color: var(--neutral-900);
  font-size: 18px;
  margin-bottom: 20px;
  font-weight: 600;
}

.form-group {
  margin-bottom: 20px;
}

/* Config Section Styles */
.config-section {
  background: var(--neutral-50);
  padding: 16px;
  border-radius: var(--radius-md);
  margin-bottom: 24px;
  border: 1px solid var(--neutral-200);
}

.config-row {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.config-row:last-child {
  margin-bottom: 0;
}

.config-item {
  flex: 1;
}

.config-item label {
  display: block;
  font-size: 12px;
  color: var(--neutral-500);
  margin-bottom: 4px;
}

.config-select {
  width: 100%;
  padding: 8px;
  border-radius: 6px;
  border: 1px solid var(--neutral-300);
  font-size: 13px;
  outline: none;
  background: var(--white);
}

.config-select:focus {
  border-color: var(--primary-color);
}

.media-config {
  flex-direction: column;
  gap: 16px;
}

.media-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.media-sub-options {
  background: var(--white);
  padding: 10px;
  border-radius: 6px;
  border: 1px solid var(--neutral-200);
  margin-left: 4px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.sub-option-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.sub-option-row label {
  font-size: 12px;
  color: var(--neutral-600);
  margin: 0;
}

.mini-select {
  padding: 4px;
  border-radius: 4px;
  border: 1px solid var(--neutral-300);
  font-size: 12px;
  width: 120px;
}

.config-section-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--neutral-500);
  margin-bottom: 4px;
  display: block;
}

.checkbox-label {
  display: flex;
  align-items: center;
  cursor: pointer;
  font-size: 13px;
  color: var(--neutral-700);
  padding: 4px 0;
}

.checkbox-label input {
  margin-right: 8px;
}

.checkbox-label:hover {
  color: var(--primary-color);
}

.form-group label {
  display: block;
  font-weight: 500;
  color: var(--neutral-900);
  font-size: 14px;
}

.label-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.brainstorm-btn {
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  color: #16a34a;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.brainstorm-btn:hover:not(:disabled) {
  background: #dcfce7;
}

.brainstorm-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.generate-action {
  margin-top: auto;
  text-align: center;
  padding-top: 24px;
}

.generate-btn {
  background: linear-gradient(to right, var(--primary-color), var(--secondary-purple));
  color: var(--white);
  border: none;
  padding: 16px 48px;
  border-radius: 30px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4);
  transition: transform 0.2s;
  display: inline-flex;
  align-items: center;
  gap: 10px;
}

.generate-btn:hover:not(:disabled) {
  transform: scale(1.02);
}

.generate-btn:disabled {
  background: var(--neutral-200);
  cursor: not-allowed;
  box-shadow: none;
}

/* Results Panel */
.results-panel {
  background: var(--white);
  border-radius: var(--radius-lg);
  padding: 24px;
  overflow-y: auto;
  box-shadow: var(--shadow-sm);
  border-left: 1px solid var(--neutral-200);
}

.empty-results {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: var(--neutral-500);
  line-height: 1.6;
  font-size: 14px;
}

.results-list {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.results-header {
  font-size: 14px;
  color: var(--neutral-500);
  margin-bottom: 8px;
}

.result-item {
  border: 1px solid var(--neutral-200);
  border-radius: var(--radius-lg);
  padding: 20px;
  background: var(--neutral-50);
  transition: all 0.2s;
}

.result-item:hover {
  background: var(--white);
  box-shadow: var(--shadow-md);
  border-color: var(--primary-color);
}

.result-item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px dashed var(--neutral-200);
}

.version-name {
  font-weight: 600;
  color: var(--primary-color);
  font-size: 14px;
}

.header-btns {
  display: flex;
  gap: 10px;
}

.use-btn {
  font-size: 12px;
  color: var(--secondary-green);
  background: #ecfdf5;
  border: none;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
}

.toggle-btn {
  font-size: 12px;
  color: var(--primary-color);
  background: #eef2ff;
  border: 1px solid #c7d2fe;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
}

.toggle-btn:hover {
  background: #e0e7ff;
}

.html-container {
  width: 100%;
  min-height: 400px;
  border: 1px solid var(--neutral-200);
  border-radius: 8px;
  overflow: hidden;
  background: #fff;
}

.html-preview-frame {
  width: 100%;
  height: 600px; /* Fixed height or dynamic */
  border: none;
  display: block;
}

.code-view {
  width: 100%;
  height: 600px;
  border: none;
  padding: 16px;
  font-family: 'Monaco', 'Consolas', monospace;
  font-size: 13px;
  background: #f8fafc;
  color: #334155;
  resize: vertical;
  outline: none;
}

.result-text {
  font-size: 15px;
  line-height: 1.8;
  color: var(--neutral-900);
  /* white-space: pre-wrap;  Markdown handles whitespace */
  margin-bottom: 16px;
  min-height: 200px;
}

/* Basic Markdown Styles */
.markdown-body :deep(h1),
.markdown-body :deep(h2),
.markdown-body :deep(h3) {
  margin-top: 24px;
  margin-bottom: 16px;
  font-weight: 600;
  line-height: 1.25;
}

.markdown-body :deep(p) {
  margin-bottom: 16px;
}

.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  padding-left: 2em;
  margin-bottom: 16px;
}

.markdown-body :deep(blockquote) {
  margin: 0;
  padding: 0 1em;
  color: var(--neutral-500);
  border-left: 0.25em solid var(--neutral-200);
}

.markdown-body :deep(strong) {
  font-weight: 600;
  color: var(--primary-color); /* Optional highlight */
}

.markdown-body :deep(img) {
  max-width: 100%;
  border-radius: 8px;
  margin-top: 10px;
  box-shadow: var(--shadow-sm);
}

.markdown-body :deep(video) {
  max-width: 100%;
  border-radius: 8px;
  margin-top: 10px;
  box-shadow: var(--shadow-sm);
  background: #000;
}

.edit-textarea {
  width: 100%;
  border: 1px solid var(--primary-color);
  border-radius: 8px;
  padding: 12px;
  font-size: 15px;
  line-height: 1.8;
  margin-bottom: 16px;
  resize: vertical;
  background: #fff;
}

.result-actions {
  display: flex;
  gap: 12px;
}

.result-actions button {
  background: var(--white);
  border: 1px solid var(--neutral-200);
  padding: 6px 12px;
  border-radius: var(--radius-md);
  font-size: 13px;
  cursor: pointer;
  color: var(--neutral-500);
  transition: all 0.2s;
}

.result-actions button:hover {
  color: var(--primary-color);
  border-color: var(--primary-color);
}

.result-actions button.active {
  background: #eff6ff;
  color: var(--primary-color);
  border-color: var(--primary-color);
}

.refine-bar {
  margin-top: 15px;
  display: flex;
  gap: 10px;
  background: #f9fafb;
  padding: 10px;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
  animation: fadeIn 0.2s ease;
}

.refine-input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 14px;
}

.btn-primary-sm {
  background: var(--primary-color);
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 500;
}

/* Loader */
.loader {
  width: 20px;
  height: 20px;
  border: 2px solid var(--white);
  border-bottom-color: transparent;
  border-radius: 50%;
  display: inline-block;
  box-sizing: border-box;
  animation: rotation 1s linear infinite;
}

.loader-small {
  width: 16px;
  height: 16px;
  border: 2px solid var(--primary-color);
  border-bottom-color: transparent;
  border-radius: 50%;
  display: inline-block;
  box-sizing: border-box;
  animation: rotation 1s linear infinite;
  margin-right: 8px;
  vertical-align: middle;
}

.loader-mini {
  width: 12px;
  height: 12px;
  border: 2px solid var(--primary-color);
  border-bottom-color: transparent;
  border-radius: 50%;
  display: inline-block;
  box-sizing: border-box;
  animation: rotation 1s linear infinite;
  margin-right: 6px;
  vertical-align: middle;
}

.status-indicator {
  margin-top: 16px;
  padding: 12px;
  background: var(--neutral-50);
  border-radius: 8px;
  color: var(--primary-color);
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px dashed var(--primary-color);
  animation: fadeIn 0.3s ease;
}

@keyframes rotation {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(5px); }
  to { opacity: 1; transform: translateY(0); }
}

/* Brainstorm Popover Styles */
.brainstorm-popover-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  z-index: 2000;
  background: transparent;
}

.brainstorm-popover {
  width: 320px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.15), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
  border: 1px solid #e5e7eb;
  z-index: 2001;
  overflow: hidden;
  animation: fadeIn 0.1s ease;
}

.popover-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f9fafb;
  border-bottom: 1px solid #e5e7eb;
}

.popover-header h4 {
  margin: 0;
  font-size: 13px;
  font-weight: 600;
  color: #374151;
}

.popover-body {
  padding: 12px;
}

.brainstorm-textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 13px;
  resize: vertical;
  outline: none;
  font-family: inherit;
}

.brainstorm-textarea:focus {
  border-color: var(--primary-color);
}

.popover-footer {
  display: flex;
  justify-content: flex-end;
  margin-top: 8px;
}

.close-btn-icon {
  background: transparent;
  border: none;
  font-size: 18px;
  color: var(--neutral-400);
  cursor: pointer;
}

.close-btn-icon:hover {
  color: var(--neutral-600);
}
</style>
