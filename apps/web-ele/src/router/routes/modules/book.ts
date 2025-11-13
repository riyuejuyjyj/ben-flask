import type { RouteRecordRaw } from 'vue-router';

const routes: RouteRecordRaw[] = [
  {
    meta: {
      icon: 'lucide:book-open',
      order: 100,
      title: '图书管理',
    },
    name: 'Library',
    path: '/library',
    children: [
      {
        name: 'Books',
        path: '/library/books',
        component: () => import('#/views/book/index.vue'),
        meta: {
          title: '图书列表',
        },
      },
    ],
  },
];

export default routes;