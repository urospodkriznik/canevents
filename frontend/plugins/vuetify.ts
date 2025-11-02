import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import { aliases, mdi } from 'vuetify/iconsets/mdi'

export default defineNuxtPlugin((nuxtApp) => {
  const vuetify = createVuetify({
    components,
    directives,
    ssr: true,
    icons: {
      defaultSet: 'mdi',
      aliases,
      sets: {
        mdi,
      },
    },
    theme: {
      defaultTheme: 'light',
      themes: {
        light: {
          colors: {
            primary: '#0033A0', // Canarias Blue
            secondary: '#FFCC00', // Canarias Yellow
            accent: '#0056D2',
            error: '#FF5252',
            info: '#0033A0',
            success: '#4CAF50',
            warning: '#FFCC00',
            background: '#f8f9fa',
            surface: '#ffffff',
          },
        },
      },
    },
    defaults: {
      VBtn: {
        style: 'text-transform: none; font-weight: 600;',
      },
      VCard: {
        style: 'border-radius: 20px;',
      },
    },
  })

  nuxtApp.vueApp.use(vuetify)
})


