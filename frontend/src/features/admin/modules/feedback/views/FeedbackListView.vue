<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppPagination from '../../../../../components/ui/AppPagination.vue'
import AdminEmptyState from '../../../components/AdminEmptyState.vue'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import { feedbackDateFormatter } from '../formatters'
import { feedbackRatingOptions, useFeedbackList } from '../composables/useFeedbackList'

const {
  feedback,
  loading,
  loadError,
  search,
  rating,
  positiveFeedbackCount,
  negativeFeedbackCount,
  filteredFeedback,
  pagination,
  load,
} = useFeedbackList()
</script>

<template>
  <div>
    <header class="border-b border-border-subtle pb-7">
      <h1 class="font-editorial text-headline-lg text-primary">Ocjene odgovora</h1>
      <p class="mt-2 max-w-reading text-body-md text-secondary">
        Pregledajte korisničke ocjene odgovora i povezane podatke.
      </p>
    </header>

    <section aria-label="Pregled ocjena odgovora" class="mt-7">
      <div class="grid gap-4 sm:grid-cols-3">
        <div class="rounded-card border border-border-subtle bg-surface p-5 shadow-paper">
          <p class="text-label-md text-secondary">Pozitivne ocjene</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">
            {{ positiveFeedbackCount }}
          </p>
          <p class="mt-1 text-code-sm text-secondary">‎</p>
        </div>
        <div class="rounded-card border border-border-subtle bg-surface p-5 shadow-paper">
          <p class="text-label-md text-secondary">Negativne ocjene</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">
            {{ negativeFeedbackCount }}
          </p>
          <p class="mt-1 text-code-sm text-secondary">‎</p>
        </div>
      </div>

      <div class="mt-6 flex flex-col gap-3 xl:flex-row">
        <label v-if="feedback.length" class="relative flex-1">
          <span class="sr-only">Pretraži ocjene</span>
          <AppIcon
            name="search"
            class="pointer-events-none absolute top-1/2 left-3 size-[18px] -translate-y-1/2 text-secondary"
          />
          <input
            v-model="search"
            type="search"
            placeholder="Pretraži po pitanju, korisniku ili funkcionalnosti"
            class="min-h-11 w-full rounded-control border border-border-subtle bg-surface pr-4 pl-10 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none"
          />
        </label>
        <fieldset
          class="flex min-h-11 items-center rounded-full bg-surface-subtle p-1 text-code-sm"
        >
          <legend class="sr-only">Filtriraj prema ocjeni</legend>
          <label
            v-for="option in feedbackRatingOptions"
            :key="option.value"
            class="relative cursor-pointer rounded-full px-3 py-2 whitespace-nowrap text-secondary hover:text-primary has-[:checked]:bg-surface has-[:checked]:text-primary has-[:checked]:shadow-sm has-[:focus-visible]:outline-2"
          >
            <input
              v-model="rating"
              type="radio"
              name="feedback-rating"
              :value="option.value"
              class="sr-only"
            />
            {{ option.label }}
          </label>
        </fieldset>
      </div>

      <AdminLoadingState v-if="loading" label="Učitavanje ocjena…" />
      <div
        v-else-if="loadError"
        role="alert"
        class="mt-6 rounded-card bg-error-container p-5 text-body-md text-on-error-container"
      >
        <p>{{ loadError }}</p>
        <button type="button" class="mt-3 text-label-md underline" @click="load">
          Pokušaj ponovo
        </button>
      </div>
      <div
        v-else-if="filteredFeedback.length"
        class="mt-6 overflow-hidden rounded-card border border-border-subtle bg-surface shadow-paper"
      >
        <div class="overflow-x-auto">
          <table class="w-full min-w-[760px] border-collapse text-left">
            <thead
              class="border-b border-border-subtle bg-surface-subtle text-code-sm text-secondary"
            >
              <tr>
                <th class="px-5 py-3 font-normal">Pitanje</th>
                <th class="px-5 py-3 font-normal">Funkcionalnost</th>
                <th class="px-5 py-3 font-normal">Vrijeme</th>
                <th class="px-5 py-3 font-normal"><span class="sr-only">Akcije</span></th>
              </tr>
            </thead>
            <tbody class="divide-y divide-border-subtle">
              <tr
                v-for="item in pagination.paginatedItems.value"
                :key="item.id"
                class="group hover:bg-interactive-hover"
              >
                <td class="max-w-md px-5 py-4">
                  <RouterLink
                    :to="{ name: 'admin-feedback-detail', params: { feedbackId: item.id } }"
                    class="flex items-center gap-3"
                  >
                    <span
                      :class="item.rating === 'like' ? 'text-emerald-700' : 'text-error'"
                      class="flex size-9 shrink-0 items-center justify-center rounded-full border border-border-subtle bg-surface-subtle"
                      :title="item.rating === 'like' ? 'Pozitivna ocjena' : 'Negativna ocjena'"
                    >
                      <AppIcon
                        :name="item.rating === 'like' ? 'thumb-up' : 'thumb-down'"
                        class="size-[18px]"
                      />
                    </span>
                    <span class="min-w-0">
                      <span class="block truncate text-label-md text-primary">
                        {{ item.question }}
                      </span>
                      <span class="mt-0.5 block text-code-sm text-secondary">
                        {{ item.username }}
                      </span>
                    </span>
                  </RouterLink>
                </td>
                <td class="px-5 py-4">
                  <span class="text-code-sm whitespace-nowrap text-secondary">{{
                    item.functionality_name
                  }}</span>
                </td>
                <td class="px-5 py-4 text-code-sm whitespace-nowrap text-secondary">
                  {{ feedbackDateFormatter.format(new Date(item.created_at)) }}
                </td>
                <td class="px-5 py-4 text-right">
                  <RouterLink
                    :to="{ name: 'admin-feedback-detail', params: { feedbackId: item.id } }"
                    aria-label="Otvori detalje ocjene"
                    class="inline-flex size-9 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary"
                  >
                    <AppIcon name="arrow" class="size-[18px] group-hover:translate-x-0.5" />
                  </RouterLink>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <AppPagination
          v-model:page="pagination.page.value"
          :page-count="pagination.pageCount.value"
          :range-start="pagination.rangeStart.value"
          :range-end="pagination.rangeEnd.value"
          :total="pagination.total.value"
        />
      </div>
      <AdminEmptyState
        v-else
        class="mt-6"
        :icon="feedback.length ? 'search' : 'thumb-up'"
        :title="feedback.length ? 'Nema rezultata' : 'Nema ocjena odgovora'"
        :description="
          feedback.length
            ? 'Promijenite pretragu ili filtere.'
            : 'Korisničke ocjene će se prikazati nakon ocjenjivanja odgovora.'
        "
      />
    </section>
  </div>
</template>
