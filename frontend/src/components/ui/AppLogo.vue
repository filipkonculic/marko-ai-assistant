<script setup lang="ts">
import headsetUrl from '../../assets/icons/assistant_headset.png'
import magnifyUrl from '../../assets/icons/assistant_magnify.png'
import regularUrl from '../../assets/icons/assistant_regular.png'

withDefaults(defineProps<{ variant?: keyof typeof icons }>(), { variant: 'regular' })

const icons = {
  regular: regularUrl,
  headset: headsetUrl,
  magnify: magnifyUrl,
}
</script>

<template>
  <img :src="icons[variant]" alt="" class="object-contain" />
</template>
