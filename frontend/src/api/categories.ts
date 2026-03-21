import { http } from './http';

export interface CategoryItem {
  id: number;
  name: string;
  color: string | null;
  sort_order: number;
  created_at: string;
}

export interface CategoryPayload {
  name: string;
  color?: string;
  sort_order: number;
}

interface CategoryListResponse {
  items: CategoryItem[];
  total: number;
}

export async function fetchCategories() {
  const { data } = await http.get<CategoryListResponse>('/categories');
  return data;
}

export async function createCategory(payload: CategoryPayload) {
  const { data } = await http.post<CategoryItem>('/categories', payload);
  return data;
}

export async function updateCategory(categoryId: number, payload: CategoryPayload) {
  const { data } = await http.put<CategoryItem>(`/categories/${categoryId}`, payload);
  return data;
}

export async function deleteCategory(categoryId: number) {
  await http.delete(`/categories/${categoryId}`);
}
