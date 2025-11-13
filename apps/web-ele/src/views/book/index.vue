<script lang="ts" setup>
import { onMounted, reactive, ref } from 'vue';

import {
  createBookApi,
  deleteBookApi,
  getBooksApi,
  updateBookApi,
} from '#/api';

import type { BookApi } from '#/api/core/book';
import { ElMessage, ElMessageBox } from 'element-plus';

defineOptions({ name: 'BooksPage' });

const loading = ref(false);
const list = ref<BookApi.Book[]>([]);
const total = ref(0);
const query = reactive({ keyword: '', page: 1, pageSize: 10 });

const dialogVisible = ref(false);
const editingId = ref<number | null>(null);
const form = reactive<Partial<BookApi.Book>>({
  title: '',
  author: '',
  isbn: '',
  published_date: '',
  category: '',
  status: 'available',
  description: '',
});

async function fetchList() {
  loading.value = true;
  try {
    const { items, total: t } = await getBooksApi({ ...query });
    list.value = items;
    total.value = t;
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  editingId.value = null;
  Object.assign(form, {
    title: '',
    author: '',
    isbn: '',
    published_date: '',
    category: '',
    status: 'available',
    description: '',
  });
  dialogVisible.value = true;
}

function openEdit(row: BookApi.Book) {
  editingId.value = row.id;
  Object.assign(form, row);
  dialogVisible.value = true;
}

async function submitForm() {
  try {
    if (!form.title) {
      ElMessage.error('请输入书名');
      return;
    }
    if (editingId.value == null) {
      await createBookApi({ ...form, title: form.title });
      ElMessage.success('创建成功');
    } else {
      await updateBookApi(editingId.value, { ...form });
      ElMessage.success('更新成功');
    }
    dialogVisible.value = false;
    await fetchList();
  } catch (e) {
    // 错误已被全局拦截器提示
  }
}

async function remove(row: BookApi.Book) {
  await ElMessageBox.confirm(`确认删除《${row.title}》?`, '提示', {
    type: 'warning',
  });
  await deleteBookApi(row.id);
  ElMessage.success('删除成功');
  await fetchList();
}

onMounted(fetchList);
</script>

<template>
  <div class="p-4">
    <div class="mb-3 flex items-center gap-3">
      <el-input
        v-model="query.keyword"
        class="max-w-[280px]"
        clearable
        placeholder="输入关键字"
        @clear="() => { query.page = 1; fetchList(); }"
        @keyup.enter="() => { query.page = 1; fetchList(); }"
      />
      <el-button type="primary" @click="() => { query.page = 1; fetchList(); }"
        >查询</el-button
      >
      <el-button type="success" @click="openCreate">新增</el-button>
    </div>

    <el-table :data="list" border stripe v-loading="loading">
      <template #empty>
        <el-empty description="暂无数据，点击新增创建图书" />
      </template>
      <el-table-column prop="title" label="书名" min-width="160" />
      <el-table-column prop="author" label="作者" min-width="120" />
      <el-table-column prop="isbn" label="ISBN" min-width="120" />
      <el-table-column prop="published_date" label="出版日期" min-width="120" />
      <el-table-column prop="category" label="分类" min-width="100" />
      <el-table-column prop="status" label="状态" min-width="100" />
      <el-table-column prop="description" label="简介" min-width="200" />
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="scope">
          <el-button link type="primary" @click="openEdit(scope.row)">编辑</el-button>
          <el-button link type="danger" @click="remove(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="mt-3 flex justify-end">
      <el-pagination
        :current-page="query.page"
        :page-size="query.pageSize"
        :page-sizes="[10, 20, 50]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @current-change="(p: number) => { query.page = p; fetchList(); }"
        @size-change="(s: number) => { query.pageSize = s; query.page = 1; fetchList(); }"
      />
    </div>

    <el-dialog v-model="dialogVisible" title="图书信息" width="600px" destroy-on-close>
      <el-form label-width="90px">
        <el-form-item label="书名">
          <el-input v-model="form.title" placeholder="请输入书名" />
        </el-form-item>
        <el-form-item label="作者">
          <el-input v-model="form.author" />
        </el-form-item>
        <el-form-item label="ISBN">
          <el-input v-model="form.isbn" />
        </el-form-item>
        <el-form-item label="出版日期">
          <el-input v-model="form.published_date" placeholder="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="form.category" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status" class="w-full">
            <el-option label="在库" value="available" />
            <el-option label="借出" value="borrowed" />
          </el-select>
        </el-form-item>
        <el-form-item label="简介">
          <el-input type="textarea" v-model="form.description" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">保存</el-button>
      </template>
    </el-dialog>
  </div>
  
</template>