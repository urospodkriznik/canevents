<template>
  <v-card
    class="event-card"
    elevation="2"
    hover
    :ripple="false"
  >
    <!-- Event Image -->
    <div class="event-image-wrapper">
      <v-img
        :src="imageError || !event.image_url ? defaultImage : event.image_url"
        height="240"
        cover
        class="event-image"
        @error="handleImageError"
      >
        <template v-slot:placeholder>
          <div class="d-flex align-center justify-center fill-height default-image-placeholder">
            <v-icon size="64" color="grey-lighten-2">mdi-image</v-icon>
          </div>
        </template>
      </v-img>
    </div>

    <v-card-title class="event-title">
      {{ event.title }}
    </v-card-title>

    <v-card-subtitle class="pb-3 pt-2">
      <div class="d-flex flex-wrap align-center ga-2">
        <v-chip
          size="small"
          color="primary"
          variant="flat"
          prepend-icon="mdi-calendar-clock"
          class="date-chip"
        >
          {{ formatDate(event.date_start) }}
        </v-chip>
        <v-chip
          v-if="event.location"
          size="small"
          color="grey-darken-1"
          variant="flat"
          prepend-icon="mdi-map-marker"
          class="location-chip"
        >
          {{ truncateText(event.location, 25) }}
        </v-chip>
      </div>
    </v-card-subtitle>

    <v-card-text v-if="event.description || (event.parking_info && event.parking_info.trim())" class="event-description">
      <p v-if="event.description" class="text-body-2 text-grey-darken-1 line-clamp-3 mb-2">
        {{ truncateText(event.description, 120) }}
      </p>
      <p v-if="event.parking_info && event.parking_info.trim()" class="text-body-2 text-grey-darken-1 line-clamp-2 parking-text">
        <v-icon size="16" color="success" class="mr-1">mdi-parking</v-icon>
        {{ event.parking_info }}
      </p>
    </v-card-text>

    <v-card-actions class="pa-4 pt-2 event-actions">
      <div class="price-display">
        <span class="price-text" :class="{ 'price-free': !event.price }">
          {{ formatPrice(event.price) }}
        </span>
      </div>
      <v-spacer />
      <v-btn
        v-if="event.ticket_url"
        :href="event.ticket_url"
        target="_blank"
        color="primary"
        variant="flat"
        prepend-icon="mdi-ticket"
        size="default"
        class="action-btn"
      >
        {{ $t('events.buyTickets') }}
      </v-btn>
      <v-btn
        v-if="event.official_url && !event.ticket_url"
        :href="event.official_url"
        target="_blank"
        color="primary"
        variant="outlined"
        prepend-icon="mdi-open-in-new"
        size="default"
        class="action-btn"
      >
        {{ $t('events.viewDetails') }}
      </v-btn>
    </v-card-actions>
  </v-card>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import type { Database } from '~/types/database'

interface Props {
  event: Database['public']['Tables']['events']['Row']
  dense?: boolean
}

const props = defineProps<Props>()

const defaultImage = 'https://images.unsplash.com/photo-1501281668745-f7f57925c3b4?w=800&h=600&fit=crop'
const imageError = ref(false)

const handleImageError = () => {
  imageError.value = true
}

// Reset error when event changes
watch(() => props.event.image_url, () => {
  imageError.value = false
})

const formatDate = (dateString: string) => {
  const date = new Date(dateString)
  const today = new Date()
  const tomorrow = new Date(today)
  tomorrow.setDate(tomorrow.getDate() + 1)
  
  const dateOnly = date.toISOString().split('T')[0]
  const todayOnly = today.toISOString().split('T')[0]
  const tomorrowOnly = tomorrow.toISOString().split('T')[0]
  
  if (dateOnly === todayOnly) {
    return `Today, ${date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}`
  } else if (dateOnly === tomorrowOnly) {
    return `Tomorrow, ${date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}`
  }
  
  return date.toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

const truncateText = (text: string, maxLength: number) => {
  if (!text) return ''
  return text.length > maxLength ? text.substring(0, maxLength) + '...' : text
}

const formatPrice = (price: number | null | undefined) => {
  if (price === null || price === undefined) {
    return 'FREE'
  }
  return `€${price.toFixed(2)}`
}
</script>

<style scoped>
.event-card {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border-radius: 20px;
  overflow: hidden;
  height: 100%;
  display: flex;
  flex-direction: column;
  background: white;
  border: 1px solid rgba(0, 0, 0, 0.08);
}

.event-card:hover {
  transform: translateY(-12px) scale(1.02);
  box-shadow: 0 20px 40px rgba(0, 51, 160, 0.15) !important;
  border-color: rgba(0, 51, 160, 0.3);
}

.event-image-wrapper {
  position: relative;
  overflow: hidden;
}

.event-image {
  transition: transform 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

.event-card:hover .event-image {
  transform: scale(1.1);
}

.parking-text {
  margin-top: 8px;
  display: flex;
  align-items: flex-start;
  gap: 4px;
}

.event-title {
  min-height: auto;
  line-height: 1.4;
  font-weight: 700;
  font-size: 1.125rem;
  color: #1a1a1a;
  padding: 20px 20px 8px 20px;
  letter-spacing: -0.01em;
}

.event-description {
  flex-grow: 1;
  padding: 0 20px;
  line-height: 1.6;
}

.line-clamp-3 {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-overflow: ellipsis;
}

.date-chip,
.location-chip {
  font-weight: 500;
  font-size: 0.75rem;
  height: 28px;
}

.event-actions {
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
}

.price-display {
  display: flex;
  align-items: center;
}

.price-text {
  font-size: 1.125rem;
  font-weight: 700;
  color: #0033A0;
  letter-spacing: 0.3px;
}

.price-free {
  color: #4CAF50;
}

:deep(.v-card-actions) {
  border-top: 1px solid rgba(0, 0, 0, 0.06);
  padding: 16px 20px !important;
}

.action-btn {
  font-weight: 600;
  text-transform: none;
  letter-spacing: 0.3px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 51, 160, 0.2);
  border: none !important;
  outline: none !important;
}

.action-btn:hover {
  box-shadow: 0 4px 12px rgba(0, 51, 160, 0.3);
  border: none !important;
  outline: none !important;
}

.action-btn:focus {
  outline: none !important;
  border: none !important;
}

.default-image-placeholder {
  background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%);
}
</style>
