import { computed, ref, watch, type ComputedRef } from 'vue'

export function usePagination<T>(items: ComputedRef<T[]>, pageSize = 10) {
  const page = ref(1)
  const total = computed(() => items.value.length)
  const pageCount = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))
  const paginatedItems = computed(() => {
    const start = (page.value - 1) * pageSize
    return items.value.slice(start, start + pageSize)
  })
  const rangeStart = computed(() => (total.value ? (page.value - 1) * pageSize + 1 : 0))
  const rangeEnd = computed(() => Math.min(page.value * pageSize, total.value))

  function resetPage() {
    page.value = 1
  }

  watch(pageCount, (count) => {
    if (page.value > count) page.value = count
  })

  return {
    page,
    pageCount,
    paginatedItems,
    rangeStart,
    rangeEnd,
    resetPage,
    total,
  }
}
