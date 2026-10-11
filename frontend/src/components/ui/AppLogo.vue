<script setup lang="ts">
import headsetUrl from '../../assets/icons/assistant_headset.png'
import regularUrl from '../../assets/icons/assistant_regular.png'
import searchMascotUrl from '../../assets/icons/search-mascot-hover.svg?url'

type LogoVariant = 'regular' | 'headset' | 'magnify'

const props = withDefaults(defineProps<{ variant?: LogoVariant }>(), { variant: 'regular' })

const icons = {
  regular: regularUrl,
  headset: headsetUrl,
}

</script>

<template>
  <object
    v-if="props.variant === 'magnify'"
    :data="searchMascotUrl"
    type="image/svg+xml"
    aria-hidden="true"
    tabindex="-1"
    class="object-contain"
  />
  <img v-else :src="icons[props.variant]" alt="" class="object-contain" />
</template>
