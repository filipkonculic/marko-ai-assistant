<script setup lang="ts">
import AppIcon from '../../../components/ui/AppIcon.vue'
import {
  sidebarNavigationActiveItemClass,
  sidebarNavigationItemClass,
} from '../../../components/ui/sidebarNavigation'
import { adminNavigation } from '../navigation'

defineProps<{ compact?: boolean }>()
</script>

<template>
  <nav
    aria-label="Administratorska navigacija"
    :class="compact ? 'flex gap-3 overflow-x-auto' : ''"
  >
    <section
      v-for="group in adminNavigation"
      :key="group.label"
      :class="compact ? 'flex shrink-0 items-center gap-2' : 'mb-8'"
    >
      <h2
        v-if="group.label"
        :class="compact ? 'sr-only' : 'mb-3 px-3 text-label-md text-secondary'"
      >
        {{ group.label }}
      </h2>
      <RouterLink
        v-for="item in group.items"
        :key="item.routeName"
        :to="{ name: item.routeName }"
        :class="sidebarNavigationItemClass"
        :active-class="sidebarNavigationActiveItemClass"
      >
        <AppIcon :name="item.icon" class="size-[18px] shrink-0" />
        {{ item.label }}
      </RouterLink>
    </section>
  </nav>
</template>
