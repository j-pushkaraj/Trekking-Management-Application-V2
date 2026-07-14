<template>
  <div>
    <!-- Navigation Bar -->
    <nav class="navbar navbar-dark bg-dark px-3 mb-4">
      <span class="navbar-brand mb-0 h1">TrekBound Trekker Portal</span>
      <span class="text-white-50 ms-auto me-3">Welcome, {{ currentUsername }}</span>
      <button @click="logout" class="btn btn-outline-light btn-sm">Logout</button>
    </nav>

    <div class="container pb-5">
      <!-- Alerts -->
      <div v-if="successMsg" class="alert alert-success alert-dismissible fade show" role="alert">
        {{ successMsg }}
        <button type="button" class="btn-close" @click="successMsg = ''"></button>
      </div>
      <div v-if="errorMsg" class="alert alert-danger alert-dismissible fade show" role="alert">
        {{ errorMsg }}
        <button type="button" class="btn-close" @click="errorMsg = ''"></button>
      </div>

      <!-- Navigation tabs -->
      <div class="card border mb-4">
        <div class="card-header bg-light">
          <ul class="nav nav-tabs card-header-tabs">
            <li class="nav-item">
              <button class="nav-link" :class="{active: activeTab === 'discover'}" @click="activeTab = 'discover'">Discover Treks</button>
            </li>
            <li class="nav-item">
              <button class="nav-link" :class="{active: activeTab === 'bookings'}" @click="activeTab = 'bookings'">My Bookings & History</button>
            </li>
            <li class="nav-item">
              <button class="nav-link" :class="{active: activeTab === 'profile'}" @click="activeTab = 'profile'">Edit Profile</button>
            </li>
          </ul>
        </div>
        
        <div class="card-body">
          <!-- Tab 1: Discover Treks -->
          <div v-show="activeTab === 'discover'">
            <!-- Filters -->
            <div class="row g-2 mb-4 p-3 bg-light rounded border">
              <div class="col-md-3">
                <input type="text" class="form-control form-control-sm" placeholder="Search name or location..." v-model="filters.search" @input="loadTreks">
              </div>
              <div class="col-md-3">
                <select class="form-select form-select-sm" v-model="filters.difficulty" @change="loadTreks">
                  <option value="">All Difficulties</option>
                  <option value="Easy">Easy</option>
                  <option value="Moderate">Moderate</option>
                  <option value="Hard">Hard</option>
                  <option value="Very Hard">Very Hard</option>
                </select>
              </div>
              <div class="col-md-3">
                <input type="text" class="form-control form-control-sm" placeholder="Filter by Location..." v-model="filters.location" @input="loadTreks">
              </div>
              <div class="col-md-3">
                <input type="text" class="form-control form-control-sm" placeholder="Filter by Duration (e.g. 3 Days)..." v-model="filters.duration" @input="loadTreks">
              </div>
            </div>

            <!-- Treks List -->
            <h4 class="mb-3">Available Expeditions</h4>
            <div class="row g-3">
              <div class="col-md-6" v-for="t in treks" :key="t.trek_id">
                <div class="card h-100 border shadow-sm">
                  <div class="card-body">
                    <div class="d-flex justify-content-between">
                      <h5 class="card-title text-primary">{{ t.trek_name }}</h5>
                      <span class="badge bg-info text-dark">{{ t.trek_difficulty }}</span>
                    </div>
                    <h6 class="card-subtitle mb-2 text-muted">{{ t.trek_location }}</h6>
                    <p class="card-text small mb-2">{{ t.trek_description }}</p>
                    <ul class="list-unstyled small mb-3">
                      <li><strong>Duration:</strong> {{ t.trek_duration }}</li>
                      <li><strong>Dates:</strong> {{ t.start_date }} to {{ t.end_date }}</li>
                      <li><strong>Available Slots:</strong> {{ t.trek_available_slots }}</li>
                      <li><strong>Status:</strong> <span class="badge bg-success">{{ t.trek_status }}</span></li>
                    </ul>
                    <button 
                      class="btn btn-sm w-100" 
                      :class="isBooked(t.trek_id) ? 'btn-success' : 'btn-primary'"
                      @click="bookTrek(t.trek_id)"
                      :disabled="isBooked(t.trek_id) || t.trek_status !== 'Open' || t.trek_available_slots <= 0"
                    >
                      {{ isBooked(t.trek_id) ? 'Booked' : (t.trek_status !== 'Open' ? 'Closed for Booking' : (t.trek_available_slots <= 0 ? 'Fully Booked' : 'Book Trek')) }}
                    </button>
                  </div>
                </div>
              </div>
              <div class="col-12 text-center py-4 text-muted" v-if="treks.length === 0">
                No open treks matching your search.
              </div>
            </div>
          </div>

          <!-- Tab 2: My Bookings & History -->
          <div v-show="activeTab === 'bookings'">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h4>My Booking Log</h4>
              <div class="d-flex gap-2 align-items-center">
                <!-- CSV export control -->
                <button 
                  @click="triggerExport" 
                  class="btn btn-outline-success btn-sm" 
                  :disabled="exportLoading"
                >
                  {{ exportLoading ? 'Processing Export...' : 'Export History to CSV' }}
                </button>
                <a 
                  v-if="csvDownloadUrl" 
                  :href="'http://127.0.0.1:5001' + csvDownloadUrl" 
                  class="btn btn-success btn-sm animate-bounce" 
                  target="_blank"
                >
                  📥 Download CSV
                </a>
              </div>
            </div>

            <!-- CSV Status banner -->
            <div v-if="exportStatus" class="alert alert-info py-2 mb-3" role="alert">
              <strong>Export Status:</strong> {{ exportStatus }}
            </div>

            <!-- Bookings Table -->
            <div class="table-responsive">
              <table class="table table-striped table-bordered align-middle">
                <thead>
                  <tr>
                    <th>Booking ID</th>
                    <th>Trek Name</th>
                    <th>Location</th>
                    <th>Dates</th>
                    <th>Booking Date</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="b in bookings" :key="b.booking_id">
                    <td>{{ b.booking_id }}</td>
                    <td>{{ b.trek_name }}</td>
                    <td>{{ b.trek_location }}</td>
                    <td>{{ b.start_date }} to {{ b.end_date }}</td>
                    <td>{{ b.booking_date }}</td>
                    <td>
                      <span class="badge" :class="b.booking_status === 'Booked' ? 'bg-primary' : b.booking_status === 'Completed' ? 'bg-success' : 'bg-danger'">
                        {{ b.booking_status }}
                      </span>
                    </td>
                    <td>
                      <button 
                        v-if="b.booking_status === 'Booked'" 
                        class="btn btn-sm btn-danger py-1 px-2"
                        @click="cancelBooking(b.booking_id)"
                      >
                        Cancel Booking
                      </button>
                      <span v-else class="text-muted small">-</span>
                    </td>
                  </tr>
                  <tr v-if="bookings.length === 0">
                    <td colspan="7" class="text-center text-muted py-4">You have not booked any treks yet.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Tab 3: Edit Profile -->
          <div v-show="activeTab === 'profile'" style="max-width: 500px;">
            <h4>Update Personal Details</h4>
            <form @submit.prevent="updateProfile" class="mt-3">
              <div class="mb-3">
                <label class="form-label">Username</label>
                <input type="text" class="form-control" v-model="profileForm.username" disabled>
                <div class="form-text">Username cannot be changed.</div>
              </div>
              <div class="mb-3">
                <label for="profile_email" class="form-label">Email address</label>
                <input type="email" class="form-control" id="profile_email" v-model="profileForm.email" required>
              </div>
              <div class="mb-3">
                <label for="profile_phone" class="form-label">Phone Number</label>
                <input type="text" class="form-control" id="profile_phone" v-model="profileForm.phone_number">
              </div>
              <div class="mb-3">
                <label for="profile_pwd" class="form-label">Change Password (leave blank to keep current)</label>
                <input type="password" class="form-control" id="profile_pwd" v-model="profileForm.password">
              </div>
              <button type="submit" class="btn btn-primary" :disabled="profileUpdating">
                {{ profileUpdating ? 'Saving...' : 'Save Profile' }}
              </button>
            </form>
          </div>

        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'UserView',
  data() {
    return {
      activeTab: 'discover',
      currentUsername: '',
      successMsg: '',
      errorMsg: '',
      treks: [],
      bookings: [],
      filters: {
        search: '',
        difficulty: '',
        location: '',
        duration: ''
      },
      profileForm: {
        username: '',
        email: '',
        phone_number: '',
        password: ''
      },
      profileUpdating: false,
      // Export task state
      exportLoading: false,
      exportStatus: '',
      csvDownloadUrl: ''
    }
  },
  mounted() {
    this.currentUsername = localStorage.getItem('username') || 'Trekker'
    this.loadTreks()
    this.loadBookings()
    this.loadProfile()
  },
  methods: {
    getHeaders() {
      return {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ' + localStorage.getItem('token')
      }
    },
    logout() {
      localStorage.clear()
      this.$router.push('/login')
    },
    async loadTreks() {
      try {
        const queryParams = new URLSearchParams()
        if (this.filters.search) queryParams.append('search', this.filters.search)
        if (this.filters.difficulty) queryParams.append('difficulty', this.filters.difficulty)
        if (this.filters.location) queryParams.append('location', this.filters.location)
        if (this.filters.duration) queryParams.append('duration', this.filters.duration)

        const res = await fetch(`http://127.0.0.1:5001/api/user/treks?${queryParams.toString()}`, { headers: this.getHeaders() })
        if (!res.ok) throw new Error("Failed to load treks")
        this.treks = await res.json()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async loadBookings() {
      try {
        const res = await fetch('http://127.0.0.1:5001/api/user/bookings', { headers: this.getHeaders() })
        if (!res.ok) throw new Error("Failed to load bookings")
        this.bookings = await res.json()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async loadProfile() {
      try {
        const res = await fetch('http://127.0.0.1:5001/api/user/profile', { headers: this.getHeaders() })
        if (!res.ok) throw new Error("Failed to load profile details")
        const data = await res.json()
        this.profileForm.username = data.username
        this.profileForm.email = data.email
        this.profileForm.phone_number = data.phone_number
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    isBooked(trekId) {
      return this.bookings.some(b => b.trek_id === trekId && b.booking_status !== 'Cancelled')
    },
    async bookTrek(trek_id) {
      this.successMsg = ''
      this.errorMsg = ''
      try {
        const res = await fetch('http://127.0.0.1:5001/api/user/bookings', {
          method: 'POST',
          headers: this.getHeaders(),
          body: JSON.stringify({ trek_id })
        })
        const data = await res.json()
        if (!res.ok) throw new Error(data.message || 'Failed to book trek')

        this.successMsg = 'Trek booked successfully!'
        this.loadTreks()
        this.loadBookings()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async cancelBooking(booking_id) {
      if (!confirm("Are you sure you want to cancel this booking?")) return
      this.successMsg = ''
      this.errorMsg = ''
      try {
        const res = await fetch(`http://127.0.0.1:5001/api/user/bookings/${booking_id}/cancel`, {
          method: 'PUT',
          headers: this.getHeaders()
        })
        const data = await res.json()
        if (!res.ok) throw new Error(data.message || 'Failed to cancel booking')

        this.successMsg = 'Booking cancelled successfully'
        this.loadTreks()
        this.loadBookings()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async updateProfile() {
      this.successMsg = ''
      this.errorMsg = ''
      this.profileUpdating = true
      try {
        const res = await fetch('http://127.0.0.1:5001/api/user/profile', {
          method: 'PUT',
          headers: this.getHeaders(),
          body: JSON.stringify({
            email: this.profileForm.email,
            phone_number: this.profileForm.phone_number,
            password: this.profileForm.password
          })
        })
        const data = await res.json()
        if (!res.ok) throw new Error(data.message)

        this.successMsg = 'Profile updated successfully!'
        this.profileForm.password = ''
      } catch (err) {
        this.errorMsg = err.message
      } finally {
        this.profileUpdating = false
      }
    },
    async triggerExport() {
      this.exportLoading = true
      this.exportStatus = 'Initiating batch CSV export job...'
      this.csvDownloadUrl = ''
      
      try {
        const res = await fetch('http://127.0.0.1:5001/api/jobs/export-bookings', {
          method: 'POST',
          headers: this.getHeaders()
        })
        const data = await res.json()
        if (!res.ok) throw new Error(data.message)

        const task_id = data.task_id
        this.pollExportTask(task_id)
      } catch (err) {
        this.errorMsg = err.message
        this.exportStatus = ''
        this.exportLoading = false
      }
    },
    pollExportTask(task_id) {
      const interval = setInterval(async () => {
        try {
          const res = await fetch(`http://127.0.0.1:5001/api/jobs/task-status/${task_id}`, { headers: this.getHeaders() })
          if (!res.ok) throw new Error("Error checking task status")
          
          const data = await res.json()
          this.exportStatus = `Export state: ${data.status}`
          
          if (data.status === 'SUCCESS') {
            clearInterval(interval)
            this.csvDownloadUrl = data.download_url
            this.exportStatus = 'Export complete! Click the button below to download.'
            this.exportLoading = false
            alert('Your booking history export job is complete!')
          } else if (data.status.startsWith('FAILED')) {
            clearInterval(interval)
            this.errorMsg = `Batch job failed: ${data.status}`
            this.exportStatus = 'Export failed.'
            this.exportLoading = false
          }
        } catch (err) {
          clearInterval(interval)
          this.errorMsg = err.message
          this.exportStatus = ''
          this.exportLoading = false
        }
      }, 1500)
    }
  }
}
</script>

<style scoped>
.animate-bounce {
  animation: bounce 2s infinite;
}
@keyframes bounce {
  0%, 20%, 50%, 80%, 100% {
    transform: translateY(0);
  }
  40% {
    transform: translateY(-5px);
  }
  60% {
    transform: translateY(-3px);
  }
}
</style>
