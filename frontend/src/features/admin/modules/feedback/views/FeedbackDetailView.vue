<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import { sourceContent } from '../../../../../utils/sourceText'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import CalendarFeedbackResult from '../components/CalendarFeedbackResult.vue'
import {
  fallbackLabel,
  feedbackDateFormatter,
  formatDuration,
  formatScore,
  sourceSelectionLabel,
} from '../formatters'
import { useFeedbackDetail } from '../composables/useFeedbackDetail'
import type { FeedbackSourceSelectionStatus } from '../types'

const { feedback, loading, loadError, sourceSummary, load } = useFeedbackDetail()

function sourceStatusClass(status: FeedbackSourceSelectionStatus) {
  return status === 'used' ? 'bg-emerald-50 text-emerald-700' : 'bg-surface-subtle text-secondary'
}
</script>

<template>
  <div>
    <RouterLink
      :to="{ name: 'admin-feedback' }"
      class="inline-flex min-h-10 items-center gap-2 text-label-md text-secondary hover:text-primary"
    >
      <AppIcon name="arrow-left" class="size-[18px]" />
      Sve ocjene
    </RouterLink>

    <AdminLoadingState v-if="loading" label="Učitavanje ocjene…" />
    <div
      v-else-if="loadError"
      role="alert"
      class="mt-5 rounded-card bg-error-container p-5 text-body-md text-on-error-container"
    >
      <p>{{ loadError }}</p>
      <button type="button" class="mt-3 text-label-md underline" @click="load">
        Pokušaj ponovo
      </button>
    </div>

    <template v-else-if="feedback">
      <header class="mt-4 border-b border-border-subtle pb-7">
        <div class="flex flex-wrap items-center gap-3">
          <p class="text-code-sm tracking-wide text-secondary uppercase">
            Ocjena #{{ feedback.id }}
          </p>
          <span
            :class="feedback.rating === 'like' ? 'text-emerald-700' : 'text-error'"
            class="inline-flex size-9 items-center justify-center rounded-full bg-surface-subtle"
          >
            <AppIcon
              :name="feedback.rating === 'like' ? 'thumb-up' : 'thumb-down'"
              class="size-[18px]"
            />
          </span>
        </div>
        <h1 class="mt-3 font-editorial text-headline-lg text-primary">Ocjena odgovora</h1>
        <p class="mt-2 text-body-md text-secondary">
          Pregledajte korisničku ocjenu odgovora i povezane podatke.
        </p>
      </header>

      <div class="mt-7 grid gap-6 xl:grid-cols-[minmax(0,1fr)_21rem] xl:items-start">
        <main class="min-w-0 space-y-6">
          <section
            aria-labelledby="question-title"
            class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
          >
            <div class="flex items-center justify-between gap-4">
              <h2 id="question-title" class="text-headline-sm text-primary">Upit</h2>
            </div>
            <p class="mt-5 whitespace-pre-wrap text-body-md text-primary">
              {{ feedback.question }}
            </p>
          </section>

          <section
            v-if="!feedback.calendar_proposal"
            aria-labelledby="answer-title"
            class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
          >
            <div class="flex h-8 items-center justify-between gap-3">
              <h2 id="answer-title" class="text-headline-sm text-primary">Odgovor</h2>
              <span
                v-if="feedback.fallback_reason"
                class="inline-flex h-8 shrink-0 items-center rounded-full bg-error-container px-3 text-code-sm text-on-error-container"
              >
                {{ fallbackLabel(feedback.fallback_reason) }}
              </span>
            </div>
            <p class="mt-5 whitespace-pre-wrap text-body-md text-primary">{{ feedback.answer }}</p>
            <p class="mt-5 text-right text-code-sm text-secondary">
              {{ formatDuration(feedback.duration_ms) }}
            </p>
          </section>

          <CalendarFeedbackResult
            v-if="feedback.calendar_proposal"
            :proposal="feedback.calendar_proposal"
            :duration-ms="feedback.duration_ms"
          />

          <section
            v-if="feedback.functionality.uses_knowledge_base"
            aria-labelledby="sources-title"
          >
            <h2 id="sources-title" class="text-headline-sm text-primary">Odabir izvora</h2>
            <p class="mt-1 text-body-md text-secondary">
              Retrieval rezultati i njihov prolazak do LLM konteksta.
            </p>
            <template v-if="feedback.sources.length">
              <div
                :class="
                  sourceSummary.reranked === null
                    ? 'sm:grid-cols-[1fr_auto_1fr]'
                    : 'sm:grid-cols-[1fr_auto_1fr_auto_1fr]'
                "
                class="mt-4 grid items-center gap-2 rounded-card border border-border-subtle bg-surface p-6 text-center shadow-paper sm:p-7"
              >
                <div>
                  <p class="text-headline-sm text-primary">{{ sourceSummary.retrieved }}</p>
                  <p class="mt-1 text-code-sm text-secondary">Retrieval rezultati</p>
                </div>
                <span class="hidden text-secondary sm:block">→</span>
                <div v-if="sourceSummary.reranked !== null">
                  <p class="text-headline-sm text-primary">{{ sourceSummary.reranked }}</p>
                  <p class="mt-1 text-code-sm text-secondary">Odabrani rerankingom</p>
                </div>
                <span v-if="sourceSummary.reranked !== null" class="hidden text-secondary sm:block"
                  >→</span
                >
                <div>
                  <p class="text-headline-sm text-primary">{{ sourceSummary.used }}</p>
                  <p class="mt-1 text-code-sm text-secondary">LLM kontekst</p>
                </div>
              </div>

              <div class="mt-6 space-y-4">
                <article
                  v-for="source in feedback.sources"
                  :key="source.chunk_id"
                  class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper"
                >
                  <div class="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
                    <div class="min-w-0">
                      <RouterLink
                        :to="{
                          name: 'admin-document-detail',
                          params: { documentId: source.document_id },
                        }"
                        class="mt-1 inline-flex items-center gap-2 text-label-md text-primary hover:underline"
                      >
                        {{ source.document_title }} (verzija {{ source.version_number }})
                        <AppIcon name="arrow" class="size-4" />
                      </RouterLink>
                      <p class="mt-1 text-code-sm text-secondary">
                        {{ source.section_title || 'Segment ' + (source.chunk_position + 1) }}
                      </p>
                    </div>
                    <dl class="grid shrink-0 grid-cols-2 gap-x-5 gap-y-1 text-code-sm">
                      <dt class="text-secondary">Embedding</dt>
                      <dd class="text-right text-primary">
                        {{ formatScore(source.embedding_score) }}
                      </dd>
                      <dt class="text-secondary">Rerank</dt>
                      <dd class="text-right text-primary">
                        {{ formatScore(source.rerank_score) }}
                      </dd>
                    </dl>
                  </div>
                  <div class="mt-5 border-t border-border-subtle pt-5">
                    <p class="whitespace-pre-wrap text-body-md text-primary">
                      {{ sourceContent(source.text) }}
                    </p>
                  </div>
                  <div class="mt-4 flex justify-end">
                    <span
                      :class="sourceStatusClass(source.selection_status)"
                      class="inline-flex min-h-7 items-center rounded-full px-3 text-code-sm"
                    >
                      {{ sourceSelectionLabel(source.selection_status) }}
                    </span>
                  </div>
                </article>
              </div>
            </template>
            <div
              v-else
              class="mt-4 rounded-card border border-dashed border-border-prominent p-8 text-center"
            >
              <AppIcon name="copy-sources" class="mx-auto size-7 text-secondary" />
              <p class="mt-3 text-label-md text-primary">Odgovor nema korištene izvore</p>
              <p class="mt-1 text-body-md text-secondary">
                Za ovaj odgovor nisu korišteni dokumenti iz baze znanja funkcionalnosti.
              </p>
            </div>
          </section>
        </main>

        <aside class="space-y-6">
          <section
            aria-labelledby="context-title"
            class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper"
          >
            <h2 id="context-title" class="text-headline-sm text-primary">Kontekst</h2>
            <dl class="mt-5 space-y-4 text-body-md">
              <div>
                <dt class="text-code-sm text-secondary">Korisnik</dt>
                <dd class="mt-1">
                  <RouterLink
                    :to="{ name: 'admin-user-detail', params: { userId: feedback.user.id } }"
                    class="inline-flex items-center gap-2 text-label-md text-primary hover:underline"
                  >
                    <span
                      v-if="!feedback.user.is_active"
                      role="img"
                      aria-label="Arhivirano"
                      title="Arhivirano"
                      class="inline-flex text-secondary"
                    >
                      <AppIcon name="archive" class="size-4" />
                    </span>
                    {{ feedback.user.username }}
                    <AppIcon name="arrow" class="size-4" />
                  </RouterLink>
                </dd>
              </div>
              <div>
                <dt class="text-code-sm text-secondary">Razgovor</dt>
                <dd class="mt-1">
                  <RouterLink
                    :to="{
                      name: 'conversation',
                      params: { conversationId: feedback.conversation_id },
                    }"
                    class="inline-flex items-center gap-2 text-label-md text-primary hover:underline"
                  >
                    <span
                      v-if="!feedback.conversation_is_active"
                      role="img"
                      aria-label="Arhivirano"
                      title="Arhivirano"
                      class="inline-flex text-secondary"
                    >
                      <AppIcon name="archive" class="size-4" />
                    </span>
                    {{ feedback.conversation_title || 'Razgovor #' + feedback.conversation_id }}
                    <AppIcon name="arrow" class="size-4" />
                  </RouterLink>
                </dd>
              </div>
              <div>
                <dt class="text-code-sm text-secondary">Funkcionalnost</dt>
                <dd class="mt-1 text-label-md text-primary">
                  {{ feedback.functionality.name }}
                </dd>
              </div>
              <div>
                <dt class="text-code-sm text-secondary">Konfiguracija</dt>
                <dd class="mt-1">
                  <RouterLink
                    v-if="feedback.configuration"
                    :to="{
                      name: 'admin-functionality-configuration-profile',
                      params: {
                        functionalityCode: feedback.configuration.functionality_code,
                        profileId: feedback.configuration.profile_id,
                      },
                      query: { revision: feedback.configuration.id },
                    }"
                    class="inline-flex items-center gap-2 text-label-md text-primary hover:underline"
                  >
                    <span
                      v-if="!feedback.configuration.profile_is_active"
                      role="img"
                      aria-label="Arhivirano"
                      title="Arhivirano"
                      class="inline-flex text-secondary"
                    >
                      <AppIcon name="archive" class="size-4" />
                    </span>
                    {{ feedback.configuration.profile_name }} (revizija
                    {{ feedback.configuration.version }})
                    <AppIcon name="arrow" class="size-4" />
                  </RouterLink>
                  <span v-else class="text-body-md text-secondary">Nije zabilježena</span>
                </dd>
              </div>
              <div v-if="feedback.functionality.uses_knowledge_base">
                <dt class="text-code-sm text-secondary">ID indeksa baze znanja</dt>
                <dd class="mt-1 text-label-md text-primary">
                  {{ feedback.index ? feedback.index.id : 'Nije zabilježen' }}
                </dd>
              </div>
              <div>
                <dt class="text-code-sm text-secondary">Zadnja promjena ocjene</dt>
                <dd class="mt-1 text-label-md text-primary">
                  {{ feedbackDateFormatter.format(new Date(feedback.updated_at)) }}
                </dd>
              </div>
            </dl>
          </section>
        </aside>
      </div>
    </template>
  </div>
</template>
