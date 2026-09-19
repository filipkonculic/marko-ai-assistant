<script setup lang="ts">
import jiraUrl from '../../assets/icons/jira.svg'
import emailUrl from '../../assets/icons/email-generic.png'
import calendarUrl from '../../assets/icons/calendar-generic.png'
import documentsUrl from '../../assets/icons/documents-generic.png'
import slackUrl from '../../assets/icons/slack.png'

defineProps<{ name: keyof typeof paths | keyof typeof imageIcons }>()
const imageIcons = {
  jira: jiraUrl,
  mail: emailUrl,
  calendar: calendarUrl,
  slack: slackUrl,
  book: documentsUrl,
}
const paths = {
  'chevron-down': 'm6 9 6 6 6-6',
  check: 'm5 12 4 4L19 6',
  plus: 'M12 5v14M5 12h14',
  menu: 'M4 6h16M4 12h16M4 18h16',
  close: 'm6 6 12 12M6 18 18 6',
  chat: 'M21 11.5a8.5 8.5 0 0 1-8.5 8.5H4l-2 2V11.5a9.5 9.5 0 0 1 19 0ZM7 10h10M7 14h6',
  'arrow-up': 'M12 19V5m-6 6 6-6 6 6',
  logout: 'M10 4H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h5m5-13 5 5-5 5M9 12h11',
  login: 'M14 4h5a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-5M3 12h12m-5-5 5 5-5 5',
  bee: 'M10.5 5.5 9 3m4.5 2.5L15 3M9.5 9V8a2.5 2.5 0 0 1 5 0v1M9 11C2 13 1 6 4.5 5.5 7 5 8.5 8 9 11Zm6 0c7 2 8-5 4.5-5.5C17 5 15.5 8 15 11ZM12 9c-2.5 0-4 2-4 5s1.5 5.5 4 7c2.5-1.5 4-4 4-7s-1.5-5-4-5ZM8 13h8m-7.5 4h7',
  user: 'M20 21v-2a7 7 0 0 0-14 0v2M17 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0',
  lock: 'M7 10V7a5 5 0 0 1 10 0v3M5 10h14v11H5zM12 14v3',
  eye: 'M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
  'eye-off':
    'm3 3 18 18M10.6 5.1 12 5c6.5 0 10 7 10 7a20 20 0 0 1-3 3.8M6.5 6.5A22 22 0 0 0 2 12s3.5 7 10 7a11 11 0 0 0 5-1.2M10 10a3 3 0 0 0 4 4',
  arrow: 'M5 12h14m-6-6 6 6-6 6',
  shield: 'M12 3 4 6v6c0 5 8 9 8 9s8-4 8-9V6zM9 12l2 2 4-4',
  key: 'm21 2-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.778 7.778 5.5 5.5 0 0 1 7.777-7.777zm0 0L15.5 7.5m0 0 3 3L22 7l-3-3m-3.5 3.5L19 4',
}
</script>

<template>
  <img
    v-if="
      name === 'jira' ||
      name === 'mail' ||
      name === 'calendar' ||
      name === 'slack' ||
      name === 'book'
    "
    :src="imageIcons[name]"
    alt=""
    class="object-contain"
  />
  <svg
    v-else
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.75"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    focusable="false"
  >
    <path :d="paths[name]" />
  </svg>
</template>
