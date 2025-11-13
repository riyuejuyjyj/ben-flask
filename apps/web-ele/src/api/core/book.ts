import { requestClient } from '#/api/request';

export namespace BookApi {
  export interface Book {
    id: number;
    title: string;
    author?: string;
    isbn?: string;
    published_date?: string;
    category?: string;
    status?: string;
    description?: string;
  }

  export interface ListResult {
    items: Book[];
    total: number;
  }
}

export async function getBooksApi(params?: {
  keyword?: string;
  page?: number;
  pageSize?: number;
}) {
  return requestClient.get<BookApi.ListResult>('/book/items', { params });
}

export async function getBookApi(id: number) {
  return requestClient.get<BookApi.Book>(`/book/items/${id}`);
}

export async function createBookApi(data: Partial<BookApi.Book> & { title: string }) {
  return requestClient.post<BookApi.Book>('/book/items', data);
}

export async function updateBookApi(id: number, data: Partial<BookApi.Book>) {
  return requestClient.put<BookApi.Book>(`/book/items/${id}`, data);
}

export async function deleteBookApi(id: number) {
  return requestClient.delete<string>(`/book/items/${id}`);
}