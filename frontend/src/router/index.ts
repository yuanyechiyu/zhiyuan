import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '@/layouts/MainLayout.vue'
import ChatView from '@/views/ChatView.vue'
import KnowledgeView from '@/views/KnowledgeView.vue'
import KnowledgeDetailView from '@/views/KnowledgeDetailView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: MainLayout,
      children: [
        {
          path: '',
          name: 'chat',
          component: ChatView,
        },
        {
          path: 'chat/:id',
          name: 'chat-detail',
          component: ChatView,
        },
        {
          path: 'knowledge',
          name: 'knowledge',
          component: KnowledgeView,
        },
        {
          path: 'knowledge/:id',
          name: 'knowledge-detail',
          component: KnowledgeDetailView,
        },
      ],
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/',
    },
  ],
})

export default router
