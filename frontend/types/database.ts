export type Json =
  | string
  | number
  | boolean
  | null
  | { [key: string]: Json | undefined }
  | Json[]

export interface Database {
  public: {
    Tables: {
      islands: {
        Row: {
          id: string
          name_en: string
          name_es: string
          code: string
        }
        Insert: {
          id?: string
          name_en: string
          name_es: string
          code: string
        }
        Update: {
          id?: string
          name_en?: string
          name_es?: string
          code?: string
        }
      }
      event_types: {
        Row: {
          id: string
          name_en: string
          name_es: string
          code: string
        }
        Insert: {
          id?: string
          name_en: string
          name_es: string
          code: string
        }
        Update: {
          id?: string
          name_en?: string
          name_es?: string
          code?: string
        }
      }
      events_candidates: {
        Row: {
          id: string
          title: string
          description: string | null
          date_start: string
          date_end: string | null
          location: string | null
          island: string | null
          event_type: string | null
          ticket_url: string | null
          official_url: string | null
          parking_info: string | null
          venue: string | null
          price: number | null
          lang: 'en' | 'es'
          status: 'pending' | 'approved' | 'rejected'
          scraped_from: string | null
          created_at: string
        }
        Insert: {
          id?: string
          title: string
          description?: string | null
          date_start: string
          date_end?: string | null
          location?: string | null
          island?: string | null
          event_type?: string | null
          ticket_url?: string | null
          official_url?: string | null
          parking_info?: string | null
          venue?: string | null
          price?: number | null
          lang?: 'en' | 'es'
          status?: 'pending' | 'approved' | 'rejected'
          scraped_from?: string | null
          created_at?: string
        }
        Update: {
          id?: string
          title?: string
          description?: string | null
          date_start?: string
          date_end?: string | null
          location?: string | null
          island?: string | null
          event_type?: string | null
          ticket_url?: string | null
          official_url?: string | null
          parking_info?: string | null
          venue?: string | null
          price?: number | null
          lang?: 'en' | 'es'
          status?: 'pending' | 'approved' | 'rejected'
          scraped_from?: string | null
          created_at?: string
        }
      }
      events: {
        Row: {
          id: string
          title: string
          description: string | null
          date_start: string
          date_end: string | null
          location: string | null
          island: string | null
          event_type: string | null
          ticket_url: string | null
          official_url: string | null
          parking_info: string | null
          venue: string | null
          price: number | null
          lang: 'en' | 'es'
          image_url: string | null
          created_at: string
        }
        Insert: {
          id?: string
          title: string
          description?: string | null
          date_start: string
          date_end?: string | null
          location?: string | null
          island?: string | null
          event_type?: string | null
          ticket_url?: string | null
          official_url?: string | null
          parking_info?: string | null
          venue?: string | null
          price?: number | null
          lang?: 'en' | 'es'
          image_url?: string | null
          created_at?: string
        }
        Update: {
          id?: string
          title?: string
          description?: string | null
          date_start?: string
          date_end?: string | null
          location?: string | null
          island?: string | null
          event_type?: string | null
          ticket_url?: string | null
          official_url?: string | null
          parking_info?: string | null
          venue?: string | null
          price?: number | null
          lang?: 'en' | 'es'
          image_url?: string | null
          created_at?: string
        }
      }
    }
  }
}

