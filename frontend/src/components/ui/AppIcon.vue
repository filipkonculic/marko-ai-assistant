<script setup lang="ts">
import jiraUrl from '../../assets/icons/jira.svg'
import emailUrl from '../../assets/icons/email-generic.png'
import calendarUrl from '../../assets/icons/calendar-generic.png'
import documentsUrl from '../../assets/icons/documents-generic.png'
import docxUrl from '../../assets/icons/docx.svg'
import slackUrl from '../../assets/icons/slack.png'
import lmStudioUrl from '../../assets/icons/lm-studio.svg'

defineProps<{ name: keyof typeof paths | keyof typeof imageIcons }>()
const imageIcons = {
  jira: jiraUrl,
  mail: emailUrl,
  calendar: calendarUrl,
  slack: slackUrl,
  book: documentsUrl,
  docx: docxUrl,
  'lm-studio': lmStudioUrl,
}
const paths = {
  'chevron-down': 'm6 9 6 6 6-6',
  check: 'm5 12 4 4L19 6',
  loader: 'M21 12a9 9 0 0 0-9-9',
  refresh: 'M20 6v5h-5M4 18v-5h5M6.1 9a7 7 0 0 1 11.8-2.6L20 11M4 13l2.1 4.6A7 7 0 0 0 17.9 15',
  minus: 'M5 12h14',
  plus: 'M12 5v14M5 12h14',
  menu: 'M4 6h16M4 12h16M4 18h16',
  close: 'm6 6 12 12M6 18 18 6',
  chat: 'M21 11.5a8.5 8.5 0 0 1-8.5 8.5H4l-2 2V11.5a9.5 9.5 0 0 1 19 0ZM7 10h10M7 14h6',
  'arrow-up': 'M12 19V5m-6 6 6-6 6 6',
  logout: 'M10 4H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h5m5-13 5 5-5 5M9 12h11',
  login: 'M14 4h5a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-5M3 12h12m-5-5 5 5-5 5',
  user: 'M20 21v-2a7 7 0 0 0-14 0v2M17 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0',
  users:
    'M16 21v-2a5 5 0 0 0-5-5H6a5 5 0 0 0-5 5v2M11 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0M17 11a4 4 0 0 0 0-8M23 21v-2a5 5 0 0 0-4-4.9',
  lock: 'M7 10V7a5 5 0 0 1 10 0v3M5 10h14v11H5zM12 14v3',
  eye: 'M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
  'eye-off':
    'm3 3 18 18M10.6 5.1 12 5c6.5 0 10 7 10 7a20 20 0 0 1-3 3.8M6.5 6.5A22 22 0 0 0 2 12s3.5 7 10 7a11 11 0 0 0 5-1.2M10 10a3 3 0 0 0 4 4',
  arrow: 'M5 12h14m-6-6 6 6-6 6',
  settings:
    'M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.09a2 2 0 0 1 1 1.74v.5a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.38a2 2 0 0 0-.73-2.73l-.15-.09a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2ZM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z',
  functionality: 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
  'folder-files': 'M3 6h7l2 2h9v13H3zM8 12h8M8 15h8',
  'open-book':
    'M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2V3ZM22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7V3Z',
  database:
    'M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3Zm0 0v6c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6',
  search: 'm21 21-4.35-4.35M19 11a8 8 0 1 1-16 0 8 8 0 0 1 16 0',
  upload: 'M12 16V4m-5 5 5-5 5 5M4 20h16',
  import: 'M12 3v12m-5-5 5 5 5-5M5 17v4h14v-4',
  file: 'M6 3h8l4 4v14H6zM14 3v5h5',
  'arrow-left': 'M19 12H5m6-6-6 6 6 6',
  key: 'm21 2-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.778 7.778 5.5 5.5 0 0 1 7.777-7.777zm0 0L15.5 7.5m0 0 3 3L22 7l-3-3m-3.5 3.5L19 4',
  copy: 'M8 8h11v11H8zM5 16H4V4h12v1',
  edit: 'M16.5 3.5a2.1 2.1 0 0 1 3 3L8 18l-4 1 1-4L16.5 3.5Z',
  archive: 'M21 8v13H3V8M1 3h22v5H1zM10 12h4',
  trash: 'M4 7h16M9 7V4h6v3m3 0-1 14H7L6 7m4 4v6m4-6v6',
  'copy-sources': 'M9 8h10v11H9zM5 16H4V4h12v1M12 12h4m-4 3h4',
  'thumb-up':
    'M7 10v11H3V10h4Zm0 9h10.4a2 2 0 0 0 1.9-1.4l1.4-5A2 2 0 0 0 18.8 10H14l.7-3.2A3.2 3.2 0 0 0 11.6 3L7 10Z',
  'thumb-down':
    'M7 14V3H3v11h4Zm0-9h10.4a2 2 0 0 1 1.9 1.4l1.4 5a2 2 0 0 1-1.9 2.6H14l.7 3.2a3.2 3.2 0 0 1-3.1 3.8L7 14Z',
}
</script>

<template>
  <img
    v-if="
      name === 'jira' ||
      name === 'mail' ||
      name === 'calendar' ||
      name === 'slack' ||
      name === 'book' ||
      name === 'docx' ||
      name === 'lm-studio'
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
