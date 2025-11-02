<template>
  <div class="list-view">
    <v-progress-linear
      v-if="loading"
      indeterminate
      color="primary"
      class="mb-4"
    />

    <div v-if="!loading && events.length === 0" class="text-center pa-8">
      <v-icon size="64" color="grey-lighten-1" class="mb-4">mdi-calendar-remove</v-icon>
      <p class="text-h6 text-grey">{{ $t('events.noEvents') }}</p>
    </div>

    <v-virtual-scroll
      v-else
      :items="events"
      height="600"
      item-height="200"
    >
      <template v-slot:default="{ item }">
        <EventCard :event="item" :dense="false" />
      </template>
    </v-virtual-scroll>
  </div>
</template>

<script setup lang="ts">
import type { Database } from '~/types/database'

interface Props {
  events: Database['public']['Tables']['events']['Row'][]
  loading: boolean
}

defineProps<Props>()
</script>

<style scoped>
.list-view {
  width: 100%;
}
</style>

