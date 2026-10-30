<script setup lang="ts">
import { computed, reactive, watch } from 'vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import {
  calendarProposalForm,
  calendarProposalPayload,
  formatCalendarDate,
  formatCalendarDateTime,
  isCalendarProposalComplete,
  shiftCalendarDate,
} from '../calendarProposal'
import type {
  CalendarEventProposal,
  CalendarEventProposalPayload,
  CalendarProposalFormValues,
} from '../types'

const props = withDefaults(
  defineProps<{
    proposal: CalendarEventProposal
    interactive?: boolean
    busy?: boolean
    error?: string
  }>(),
  { interactive: true, busy: false, error: '' },
)
const emit = defineEmits<{
  confirm: [proposalId: number, payload: CalendarEventProposalPayload]
  cancel: [proposalId: number]
}>()

const form = reactive<CalendarProposalFormValues>({
  title: '',
  description: '',
  location: '',
  isAllDay: false,
  startsAt: '',
  endsAt: '',
})

watch(
  () => props.proposal,
  (proposal) => {
    Object.assign(form, calendarProposalForm(proposal))
  },
  { immediate: true },
)

function handleAllDayChange() {
  form.startsAt = ''
  form.endsAt = ''
}

const editable = computed(
  () => props.interactive && props.proposal.status === 'draft' && !props.busy,
)
const complete = computed(() => isCalendarProposalComplete(form))

function payload(): CalendarEventProposalPayload {
  return calendarProposalPayload(form)
}

const statusText = computed(() => {
  if (props.proposal.status === 'created') return 'Događaj je kreiran u kalendaru.'
  if (props.proposal.status === 'failed') return 'Kreiranje događaja nije uspjelo.'
  if (props.proposal.status === 'cancelled') return 'Prijedlog je otkazan.'
  if (props.proposal.status === 'submitting') return 'Kreiram događaj u kalendaru…'
  return 'Pregledajte i po potrebi izmijenite podatke prije kreiranja događaja.'
})
</script>

<template>
  <section
    class="mt-4 rounded-card border border-border-subtle bg-surface-subtle p-4 sm:p-5"
    :aria-labelledby="`calendar-proposal-${proposal.id}`"
  >
    <div class="flex items-start gap-3">
      <span
        class="flex size-9 shrink-0 items-center justify-center rounded-full bg-surface text-primary"
      >
        <AppIcon name="calendar" class="size-5" />
      </span>
      <div class="min-w-0 flex-1">
        <h3 :id="`calendar-proposal-${proposal.id}`" class="text-label-md text-primary">
          Prijedlog događaja
        </h3>
        <p class="mt-1 text-body-md text-secondary">{{ statusText }}</p>
      </div>
    </div>

    <form
      v-if="proposal.status === 'draft'"
      class="mt-5 space-y-4"
      @submit.prevent="emit('confirm', proposal.id, payload())"
    >
      <div>
        <label :for="`proposal-title-${proposal.id}`" class="mb-2 block text-label-md text-primary">
          Naziv
        </label>
        <input
          :id="`proposal-title-${proposal.id}`"
          v-model="form.title"
          maxlength="255"
          required
          :disabled="!editable"
          class="h-11 w-full rounded-control border border-border-subtle bg-surface-container-lowest px-4 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
        />
      </div>

      <div class="grid gap-4 sm:grid-cols-2">
        <div>
          <label
            :for="`proposal-location-${proposal.id}`"
            class="mb-2 block text-label-md text-primary"
          >
            Lokacija <span class="font-normal text-secondary">(opciono)</span>
          </label>
          <input
            :id="`proposal-location-${proposal.id}`"
            v-model="form.location"
            maxlength="500"
            :disabled="!editable"
            class="h-11 w-full rounded-control border border-border-subtle bg-surface-container-lowest px-4 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
          />
        </div>
        <label class="flex min-h-11 items-center gap-3 self-end text-label-md text-primary">
          <input
            v-model="form.isAllDay"
            type="checkbox"
            :disabled="!editable"
            class="size-4 rounded border-border-prominent accent-primary"
            @change="handleAllDayChange"
          />
          Cjelodnevni događaj
        </label>
      </div>

      <div class="grid gap-4 sm:grid-cols-2">
        <div>
          <label
            :for="`proposal-start-at-${proposal.id}`"
            class="mb-2 block text-label-md text-primary"
          >
            Početak
          </label>
          <input
            :id="`proposal-start-at-${proposal.id}`"
            v-model="form.startsAt"
            :type="form.isAllDay ? 'date' : 'datetime-local'"
            lang="bs-BA"
            required
            :disabled="!editable"
            class="h-11 w-full rounded-control border border-border-subtle bg-surface-container-lowest px-4 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
          />
        </div>
        <div>
          <label
            :for="`proposal-end-at-${proposal.id}`"
            class="mb-2 block text-label-md text-primary"
          >
            Završetak
          </label>
          <input
            :id="`proposal-end-at-${proposal.id}`"
            v-model="form.endsAt"
            :type="form.isAllDay ? 'date' : 'datetime-local'"
            lang="bs-BA"
            required
            :disabled="!editable"
            class="h-11 w-full rounded-control border border-border-subtle bg-surface-container-lowest px-4 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
          />
        </div>
      </div>

      <div>
        <label
          :for="`proposal-description-${proposal.id}`"
          class="mb-2 block text-label-md text-primary"
        >
          Opis <span class="font-normal text-secondary">(opciono)</span>
        </label>
        <textarea
          :id="`proposal-description-${proposal.id}`"
          v-model="form.description"
          rows="3"
          :disabled="!editable"
          class="w-full resize-y rounded-control border border-border-subtle bg-surface-container-lowest px-4 py-3 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
        />
      </div>

      <p v-if="error" role="alert" class="text-body-md text-error">{{ error }}</p>
      <div v-if="interactive" class="flex flex-wrap justify-end gap-3">
        <button
          type="button"
          :disabled="busy"
          class="min-h-10 rounded-full border border-border-prominent px-4 text-label-md text-primary hover:bg-interactive-hover disabled:opacity-60"
          @click="emit('cancel', proposal.id)"
        >
          Otkaži
        </button>
        <button
          type="submit"
          :disabled="busy || !complete"
          class="inline-flex min-h-10 items-center gap-2 rounded-full bg-primary-container px-4 text-label-md text-on-primary hover:bg-primary-hover disabled:opacity-60"
        >
          <span
            v-if="busy"
            class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
          />
          {{ busy ? 'Kreiranje…' : 'Kreiraj događaj' }}
        </button>
      </div>
    </form>

    <div v-else class="mt-5">
      <dl class="grid gap-3 text-body-md sm:grid-cols-2">
        <div>
          <dt class="text-code-sm text-secondary">Naziv</dt>
          <dd class="mt-1 text-primary">{{ proposal.title || 'Nije definisano' }}</dd>
        </div>
        <div>
          <dt class="text-code-sm text-secondary">Lokacija</dt>
          <dd class="mt-1 text-primary">{{ proposal.location || 'Nije definisano' }}</dd>
        </div>
        <div>
          <dt class="text-code-sm text-secondary">Početak</dt>
          <dd class="mt-1 text-primary">
            {{
              proposal.is_all_day
                ? formatCalendarDate(proposal.starts_on)
                : formatCalendarDateTime(proposal.starts_at, proposal.timezone)
            }}
          </dd>
        </div>
        <div>
          <dt class="text-code-sm text-secondary">Završetak</dt>
          <dd class="mt-1 text-primary">
            {{
              proposal.is_all_day
                ? formatCalendarDate(
                    proposal.ends_on ? shiftCalendarDate(proposal.ends_on, -1) : null,
                  )
                : formatCalendarDateTime(proposal.ends_at, proposal.timezone)
            }}
          </dd>
        </div>
      </dl>
      <p v-if="proposal.description" class="mt-4 whitespace-pre-line text-body-md text-secondary">
        {{ proposal.description }}
      </p>
      <p v-if="error" role="alert" class="mt-4 text-body-md text-error">{{ error }}</p>
      <div
        v-if="interactive && ['failed', 'submitting'].includes(proposal.status)"
        class="mt-4 flex flex-wrap justify-end gap-3"
      >
        <button
          v-if="proposal.status === 'failed'"
          type="button"
          :disabled="busy"
          class="min-h-10 rounded-full border border-border-prominent px-4 text-label-md text-primary hover:bg-interactive-hover disabled:opacity-60"
          @click="emit('cancel', proposal.id)"
        >
          Otkaži prijedlog
        </button>
        <button
          type="button"
          :disabled="busy"
          class="inline-flex min-h-10 items-center gap-2 rounded-full bg-primary-container px-4 text-label-md text-on-primary hover:bg-primary-hover disabled:opacity-60"
          @click="emit('confirm', proposal.id, payload())"
        >
          <span
            v-if="busy"
            class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
          />
          {{ busy ? 'Kreiranje…' : 'Pokušaj ponovo' }}
        </button>
      </div>
    </div>
  </section>
</template>
