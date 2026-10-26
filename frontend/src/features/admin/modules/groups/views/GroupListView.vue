<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppDeleteDialog from '../../../../../components/ui/AppDeleteDialog.vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import AppPagination from '../../../../../components/ui/AppPagination.vue'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import { useGroupList } from '../composables/useGroupList'

const {
  groups,
  loading,
  saving,
  loadError,
  saveError,
  selectedGroup,
  deleting,
  deleteError,
  search,
  form,
  filteredGroups,
  pagination,
  load,
  openCreateDialog,
  closeCreateDialog,
  openDeleteDialog,
  closeDeleteDialog,
  remove,
  submit,
} = useGroupList()
</script>

<template>
  <div>
    <header
      class="flex flex-col gap-5 border-b border-border-subtle pb-7 sm:flex-row sm:items-end sm:justify-between"
    >
      <div>
        <h1 class="font-editorial text-headline-lg text-primary">Grupe</h1>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Upravljajte korisničkim grupama.
        </p>
      </div>
      <button
        type="button"
        class="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover"
        @click="openCreateDialog"
      >
        <AppIcon name="plus" class="size-[18px]" />
        Nova grupa
      </button>
    </header>

    <section aria-label="Pregled grupa" class="mt-7">
      <div class="grid gap-4 sm:grid-cols-3">
        <div class="rounded-card border border-border-subtle bg-surface p-5 shadow-paper">
          <p class="text-label-md text-secondary">Ukupno grupa</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">{{ groups.length }}</p>
          <p class="mt-1 text-code-sm text-secondary">‎</p>
        </div>
      </div>

      <label v-if="groups.length" class="relative mt-6 block">
        <span class="sr-only">Pretraži grupe</span>
        <AppIcon
          name="search"
          class="pointer-events-none absolute top-1/2 left-3 size-[18px] -translate-y-1/2 text-secondary"
        />
        <input
          v-model="search"
          type="search"
          placeholder="Pretraži po nazivu"
          class="min-h-11 w-full rounded-control border border-border-subtle bg-surface pr-4 pl-10 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none"
        />
      </label>

      <AdminLoadingState v-if="loading" label="Učitavanje grupa…" />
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
        v-else-if="filteredGroups.length"
        class="mt-6 overflow-hidden rounded-card border border-border-subtle bg-surface shadow-paper"
      >
        <table class="w-full border-collapse text-left">
          <thead
            class="border-b border-border-subtle bg-surface-subtle text-code-sm text-secondary"
          >
            <tr>
              <th class="px-5 py-3 font-normal">Naziv</th>
              <th class="px-5 py-3 font-normal"><span class="sr-only">Akcije</span></th>
            </tr>
          </thead>
          <tbody class="divide-y divide-border-subtle">
            <tr
              v-for="group in pagination.paginatedItems.value"
              :key="group.id"
              class="hover:bg-interactive-hover"
            >
              <td class="px-5 py-4">
                <RouterLink
                  :to="{ name: 'admin-group-detail', params: { groupId: group.id } }"
                  class="flex items-center gap-3"
                >
                  <span
                    class="flex size-9 shrink-0 items-center justify-center rounded-full border border-border-subtle bg-surface-subtle text-secondary"
                  >
                    <AppIcon name="users" class="size-[18px]" />
                  </span>
                  <span class="text-label-md text-primary">{{ group.name }}</span>
                </RouterLink>
              </td>
              <td class="px-5 py-4 text-right whitespace-nowrap">
                <div class="inline-flex items-center gap-1">
                  <button
                    type="button"
                    :disabled="deleting"
                    :aria-label="`Obriši grupu ${group.name}`"
                    title="Obriši grupu"
                    class="inline-flex size-9 items-center justify-center rounded-control text-error hover:bg-surface-subtle disabled:opacity-60"
                    @click="openDeleteDialog(group)"
                  >
                    <AppIcon name="trash" class="size-[18px]" />
                  </button>
                  <RouterLink
                    :to="{ name: 'admin-group-detail', params: { groupId: group.id } }"
                    :aria-label="`Otvori grupu ${group.name}`"
                    class="inline-flex size-9 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary"
                  >
                    <AppIcon name="arrow" class="size-[18px]" />
                  </RouterLink>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
        <AppPagination
          v-model:page="pagination.page.value"
          :page-count="pagination.pageCount.value"
          :range-start="pagination.rangeStart.value"
          :range-end="pagination.rangeEnd.value"
          :total="pagination.total.value"
        />
      </div>
      <div
        v-else
        class="mt-6 rounded-card border border-dashed border-border-prominent p-12 text-center"
      >
        <AppIcon :name="groups.length ? 'search' : 'users'" class="mx-auto size-8 text-secondary" />
        <h2 class="mt-4 text-headline-sm text-primary">
          {{ groups.length ? 'Nema rezultata' : 'Nema grupa' }}
        </h2>
        <p class="mt-2 text-body-md text-secondary">
          {{ groups.length ? 'Promijenite pretragu.' : 'Kreirajte prvu grupu.' }}
        </p>
      </div>
    </section>

    <dialog
      ref="createDialog"
      aria-labelledby="create-group-title"
      class="m-auto max-h-[90dvh] w-[calc(100%-2rem)] max-w-2xl overflow-y-auto rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
      @click.self="closeCreateDialog"
    >
      <form class="p-6 sm:p-8" @submit.prevent="submit">
        <div class="flex items-start justify-between gap-4">
          <div>
            <h2 id="create-group-title" class="font-editorial text-headline-lg text-primary">
              Nova grupa
            </h2>
            <p class="mt-2 text-body-md text-secondary">Unesite naziv nove korisničke grupe.</p>
          </div>
          <button
            type="button"
            aria-label="Zatvori"
            class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover"
            @click="closeCreateDialog"
          >
            <AppIcon name="close" class="size-5" />
          </button>
        </div>
        <div class="mt-7">
          <AppInput
            id="create-group-name"
            v-model.trim="form.name"
            label="Naziv"
            required
            maxlength="150"
            :disabled="saving"
          />
        </div>
        <p v-if="saveError" role="alert" class="mt-5 text-body-md text-error">{{ saveError }}</p>
        <div class="mt-7 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <button
            type="button"
            :disabled="saving"
            class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover disabled:opacity-60"
            @click="closeCreateDialog"
          >
            Otkaži
          </button>
          <button
            type="submit"
            :disabled="saving || !form.name"
            class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
          >
            <span
              v-if="saving"
              class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
            />
            {{ saving ? 'Kreiranje…' : 'Kreiraj grupu' }}
          </button>
        </div>
      </form>
    </dialog>

    <AppDeleteDialog
      id="delete-group"
      ref="deleteDialog"
      title="Obriši grupu?"
      description="Grupa će biti obrisana. Korisnici i dokumenti povezani s grupom neće biti obrisani."
      :subject="selectedGroup?.name || ''"
      :busy="deleting"
      :error="deleteError"
      @close="closeDeleteDialog"
      @confirm="remove"
    />
  </div>
</template>
