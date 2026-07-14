<template>
  <div>
    <!-- Navigation Bar -->
    <nav class="navbar navbar-dark bg-dark px-3 mb-4">
      <span class="navbar-brand mb-0 h1">TrekBound Admin Dashboard</span>
      <button @click="logout" class="btn btn-outline-light btn-sm">Logout</button>
    </nav>

    <div class="container-fluid px-4 pb-5">
      <!-- Alerts -->
      <div v-if="successMsg" class="alert alert-success alert-dismissible fade show" role="alert">
        {{ successMsg }}
        <button type="button" class="btn-close" @click="successMsg = ''"></button>
      </div>
      <div v-if="errorMsg" class="alert alert-danger alert-dismissible fade show" role="alert">
        {{ errorMsg }}
        <button type="button" class="btn-close" @click="errorMsg = ''"></button>
      </div>

      <!-- Quick Stats -->
      <div class="row g-3 mb-4">
        <div class="col-md-3">
          <div class="card bg-primary text-white p-3 border shadow-sm">
            <h6 class="text-uppercase text-white-50">Total Treks</h6>
            <h2 class="mb-0 fw-bold">{{ stats.total_treks }}</h2>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-success text-white p-3 border shadow-sm">
            <h6 class="text-uppercase text-white-50">Total Users</h6>
            <h2 class="mb-0 fw-bold">{{ stats.total_users }}</h2>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-info text-white p-3 border shadow-sm">
            <h6 class="text-uppercase text-white-50">Total Staff</h6>
            <h2 class="mb-0 fw-bold">{{ stats.total_staff }}</h2>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-warning text-dark p-3 border shadow-sm">
            <h6 class="text-uppercase text-dark-50">Total Bookings</h6>
            <h2 class="mb-0 fw-bold">{{ stats.total_bookings }}</h2>
          </div>
        </div>
      </div>

      <!-- Analytics Section (ChartJS) -->
      <div class="row g-4 mb-5 border-bottom pb-4">
        <h3 class="mb-3">Analytics & Charts</h3>
        <div class="col-md-6">
          <div class="card p-3 border shadow-sm">
            <h5 class="text-center">Popular Treks (Bookings Count)</h5>
            <div style="height: 250px; position: relative;">
              <canvas id="popularTreksChart"></canvas>
            </div>
          </div>
        </div>
        <div class="col-md-6">
          <div class="card p-3 border shadow-sm">
            <h5 class="text-center">User Participation (Active Bookings)</h5>
            <div style="height: 250px; position: relative;">
              <canvas id="participationChart"></canvas>
            </div>
          </div>
        </div>
      </div>

      <!-- Main Action Tabs (Trek, Staff, Users, History, Jobs) -->
      <div class="card border mb-4">
        <div class="card-header bg-light">
          <ul class="nav nav-tabs card-header-tabs">
            <li class="nav-item">
              <button class="nav-link" :class="{active: activeTab === 'treks'}" @click="activeTab = 'treks'">Manage Treks</button>
            </li>
            <li class="nav-item">
              <button class="nav-link" :class="{active: activeTab === 'staff'}" @click="activeTab = 'staff'">Manage Staff</button>
            </li>
            <li class="nav-item">
              <button class="nav-link" :class="{active: activeTab === 'users'}" @click="activeTab = 'users'">Manage Users & Status</button>
            </li>
            <li class="nav-item">
              <button class="nav-link" :class="{active: activeTab === 'history'}" @click="activeTab = 'history'">Historical Booking Data</button>
            </li>
            <li class="nav-item">
              <button class="nav-link" :class="{active: activeTab === 'jobs'}" @click="activeTab = 'jobs'">Background Jobs</button>
            </li>
          </ul>
        </div>
        <div class="card-body">
          <!-- Tab Content 1: Manage Treks -->
          <div v-show="activeTab === 'treks'">
            <div class="row g-4">
              <!-- Add / Edit Trek Form -->
              <div class="col-lg-4 border-end">
                <h4>{{ trekForm.trek_id ? 'Edit Trek Route' : 'Create Trek Route' }}</h4>
                <form @submit.prevent="saveTrek">
                  <div class="mb-2">
                    <label class="form-label mb-1">Trek Name</label>
                    <input type="text" class="form-control form-control-sm" v-model="trekForm.trek_name" required>
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">Location</label>
                    <input type="text" class="form-control form-control-sm" v-model="trekForm.trek_location" required>
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">Difficulty</label>
                    <select class="form-select form-select-sm" v-model="trekForm.trek_difficulty">
                      <option value="Easy">Easy</option>
                      <option value="Moderate">Moderate</option>
                      <option value="Hard">Hard</option>
                      <option value="Very Hard">Very Hard</option>
                    </select>
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">Duration (e.g., "3 Days")</label>
                    <input type="text" class="form-control form-control-sm" v-model="trekForm.trek_duration" required>
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">Slots</label>
                    <input type="number" class="form-control form-control-sm" v-model="trekForm.trek_available_slots" required>
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">Description</label>
                    <textarea class="form-control form-control-sm" rows="2" v-model="trekForm.trek_description" required></textarea>
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">Start Date</label>
                    <input type="date" class="form-control form-control-sm" v-model="trekForm.start_date" required>
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">End Date</label>
                    <input type="date" class="form-control form-control-sm" v-model="trekForm.end_date" required>
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">Assign Staff</label>
                    <select class="form-select form-select-sm" v-model="trekForm.staff_id">
                      <option :value="null">None</option>
                      <option v-for="s in staffList" :key="s.user_id" :value="s.user_id">{{ s.username }}</option>
                    </select>
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">Status</label>
                    <select class="form-select form-select-sm" v-model="trekForm.trek_status">
                      <option value="Pending">Pending</option>
                      <option value="Approved">Approved</option>
                      <option value="Open">Open</option>
                      <option value="Closed">Closed</option>
                      <option value="Started">Started</option>
                      <option value="Completed">Completed</option>
                    </select>
                  </div>
                  <div class="mt-3">
                    <button type="submit" class="btn btn-primary btn-sm me-2">Save</button>
                    <button type="button" @click="resetTrekForm" class="btn btn-secondary btn-sm" v-if="trekForm.trek_id">Cancel Edit</button>
                  </div>
                </form>
              </div>

              <!-- Treks List -->
              <div class="col-lg-8">
                <div class="d-flex justify-content-between align-items-center mb-3">
                  <h4>All Trek Routes</h4>
                  <input type="text" class="form-control form-control-sm w-50" placeholder="Search by name, location, or difficulty..." v-model="trekSearch" @input="loadTreks">
                </div>
                <div class="table-responsive">
                  <table class="table table-striped table-sm border align-middle">
                    <thead>
                      <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Location</th>
                        <th>Difficulty</th>
                        <th>Dates</th>
                        <th>Staff</th>
                        <th>Status</th>
                        <th>Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="t in treksList" :key="t.trek_id">
                        <td>{{ t.trek_id }}</td>
                        <td>{{ t.trek_name }}</td>
                        <td>{{ t.trek_location }}</td>
                        <td>{{ t.trek_difficulty }}</td>
                        <td>{{ t.start_date }} to {{ t.end_date }}</td>
                        <td>{{ t.staff_name }}</td>
                        <td><span class="badge bg-secondary">{{ t.trek_status }}</span></td>
                        <td>
                          <button class="btn btn-warning btn-xs me-1" @click="editTrek(t)">Edit</button>
                          <button class="btn btn-danger btn-xs" @click="deleteTrek(t.trek_id)">Delete</button>
                        </td>
                      </tr>
                      <tr v-if="treksList.length === 0">
                        <td colspan="8" class="text-center">No treks found.</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>

          <!-- Tab Content 2: Manage Staff -->
          <div v-show="activeTab === 'staff'">
            <div class="row g-4">
              <!-- Add Staff Form -->
              <div class="col-md-4 border-end">
                <h4>Register New Trek Staff</h4>
                <form @submit.prevent="registerStaff">
                  <div class="mb-2">
                    <label class="form-label mb-1">Username</label>
                    <input type="text" class="form-control form-control-sm" v-model="staffForm.username" required>
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">Email</label>
                    <input type="email" class="form-control form-control-sm" v-model="staffForm.email" required>
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">Phone Number</label>
                    <input type="text" class="form-control form-control-sm" v-model="staffForm.phone_number">
                  </div>
                  <div class="mb-2">
                    <label class="form-label mb-1">Password</label>
                    <input type="password" class="form-control form-control-sm" v-model="staffForm.password" required>
                  </div>
                  <button type="submit" class="btn btn-success btn-sm mt-2">Add Staff</button>
                </form>
              </div>

              <!-- Staff List -->
              <div class="col-md-8">
                <h4>Registered Trek Staff</h4>
                <div class="table-responsive">
                  <table class="table table-striped table-sm border align-middle">
                    <thead>
                      <tr>
                        <th>ID</th>
                        <th>Username</th>
                        <th>Email</th>
                        <th>Phone</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="s in staffList" :key="s.user_id">
                        <td>{{ s.user_id }}</td>
                        <td>{{ s.username }}</td>
                        <td>{{ s.email }}</td>
                        <td>{{ s.phone_number || 'None' }}</td>
                        <td>
                          <span class="badge" :class="s.is_active ? 'bg-success' : 'bg-danger'">
                            {{ s.is_active ? 'Active' : 'Deactivated' }}
                          </span>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>

          <!-- Tab Content 3: Manage Users & Status (Blacklist) -->
          <div v-show="activeTab === 'users'">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h4>All Registered Accounts</h4>
              <input type="text" class="form-control form-control-sm w-25" placeholder="Search by name or email..." v-model="userSearch" @input="loadUsers">
            </div>
            <div class="table-responsive">
              <table class="table table-striped table-sm border align-middle">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Username</th>
                    <th>Email</th>
                    <th>Phone</th>
                    <th>Role</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="u in usersList" :key="u.user_id">
                    <td>{{ u.user_id }}</td>
                    <td>{{ u.username }}</td>
                    <td>{{ u.email }}</td>
                    <td>{{ u.phone_number || 'None' }}</td>
                    <td><span class="badge bg-secondary">{{ u.role }}</span></td>
                    <td>
                      <span class="badge" :class="u.is_active ? 'bg-success' : 'bg-danger'">
                        {{ u.is_active ? 'Active' : 'Blacklisted / Deactivated' }}
                      </span>
                    </td>
                    <td>
                      <button class="btn btn-xs" :class="u.is_active ? 'btn-danger' : 'btn-success'" @click="toggleUserStatus(u)">
                        {{ u.is_active ? 'Deactivate / Blacklist' : 'Activate' }}
                      </button>
                    </td>
                  </tr>
                  <tr v-if="usersList.length === 0">
                    <td colspan="7" class="text-center">No accounts found.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Tab Content 4: Historical Booking Data -->
          <div v-show="activeTab === 'history'">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h4>All Historical Bookings</h4>
              <input type="text" class="form-control form-control-sm w-25" placeholder="Search user, trek, location..." v-model="historySearch" @input="loadHistory">
            </div>
            <div class="table-responsive">
              <table class="table table-striped table-sm border align-middle">
                <thead>
                  <tr>
                    <th>Booking ID</th>
                    <th>User</th>
                    <th>Trek Name</th>
                    <th>Location</th>
                    <th>Dates</th>
                    <th>Booking Date</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="h in historyList" :key="h.booking_id">
                    <td>{{ h.booking_id }}</td>
                    <td>{{ h.username }} (ID: {{ h.user_id }})</td>
                    <td>{{ h.trek_name }}</td>
                    <td>{{ h.trek_location }}</td>
                    <td>{{ h.start_date }} to {{ h.end_date }}</td>
                    <td>{{ h.booking_date }}</td>
                    <td>
                      <span class="badge" :class="h.booking_status === 'Booked' ? 'bg-primary' : h.booking_status === 'Completed' ? 'bg-success' : 'bg-danger'">
                        {{ h.booking_status }}
                      </span>
                    </td>
                  </tr>
                  <tr v-if="historyList.length === 0">
                    <td colspan="7" class="text-center">No booking records found.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Tab Content 5: Background Jobs -->
          <div v-show="activeTab === 'jobs'">
            <h4>Simulate Scheduled Batch Jobs</h4>
            <p class="text-muted">Trigger scheduled jobs directly from this control panel.</p>
            
            <div class="row g-4 mt-2">
              <div class="col-md-6">
                <div class="card p-3 border">
                  <h5>Daily Reminders</h5>
                  <p class="small text-muted">Checks for treks starting in the next 3 days and sends alert notifications to registered users (simulated via API response & console output).</p>
                  <button @click="triggerReminders" class="btn btn-primary btn-sm" :disabled="jobsLoading">
                    Trigger Daily Reminders Job
                  </button>
                  <div class="mt-3 p-2 bg-light border small" style="max-height: 150px; overflow-y: auto;" v-if="remindersLog.length">
                    <strong>Logs:</strong>
                    <div v-for="(l, idx) in remindersLog" :key="idx">{{ l.message }}</div>
                  </div>
                </div>
              </div>
              <div class="col-md-6">
                <div class="card p-3 border">
                  <h5>Monthly Activity HTML Report</h5>
                  <p class="small text-muted">Generates a detailed summary of trekking bookings, popular treks, and active participation. Output is generated as an HTML report file in the static directory.</p>
                  <button @click="triggerMonthlyReport" class="btn btn-success btn-sm" :disabled="jobsLoading">
                    Generate Monthly Report
                  </button>
                  <div class="mt-3" v-if="monthlyReportUrl">
                    <a :href="'http://127.0.0.1:5001' + monthlyReportUrl" target="_blank" class="btn btn-outline-dark btn-sm">
                      View Generated Report (HTML)
                    </a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { Chart, registerables } from 'chart.js'
Chart.register(...registerables)

export default {
  name: 'AdminView',
  data() {
    return {
      activeTab: 'treks',
      successMsg: '',
      errorMsg: '',
      stats: {
        total_treks: 0,
        total_users: 0,
        total_staff: 0,
        total_bookings: 0
      },
      trekSearch: '',
      userSearch: '',
      historySearch: '',
      treksList: [],
      staffList: [],
      usersList: [],
      historyList: [],
      trekForm: {
        trek_id: null,
        trek_name: '',
        trek_location: '',
        trek_difficulty: 'Moderate',
        trek_duration: '1 Day',
        trek_description: '',
        trek_available_slots: 10,
        trek_status: 'Pending',
        start_date: '',
        end_date: '',
        staff_id: null
      },
      staffForm: {
        username: '',
        email: '',
        phone_number: '',
        password: ''
      },
      // Jobs simulations
      jobsLoading: false,
      remindersLog: [],
      monthlyReportUrl: '',
      popularChart: null,
      participationChart: null
    }
  },
  mounted() {
    this.loadStats()
    this.loadTreks()
    this.loadStaff()
    this.loadUsers()
    this.loadHistory()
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
    async loadStats() {
      try {
        const res = await fetch('http://127.0.0.1:5001/api/admin/stats', { headers: this.getHeaders() })
        if (!res.ok) throw new Error("Failed to load stats")
        const data = await res.json()
        this.stats = data

        this.$nextTick(() => {
          this.renderCharts(data.popular_treks, data.participation_stats)
        })
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    renderCharts(popularData, participationData) {
      // Destroy previous charts if they exist
      if (this.popularChart) this.popularChart.destroy()
      if (this.participationChart) this.participationChart.destroy()

      const popCtx = document.getElementById('popularTreksChart').getContext('2d')
      const partCtx = document.getElementById('participationChart').getContext('2d')

      this.popularChart = new Chart(popCtx, {
        type: 'bar',
        data: {
          labels: popularData.map(d => d.trek_name),
          datasets: [{
            label: 'Bookings Count',
            data: popularData.map(d => d.bookings_count),
            backgroundColor: '#0d6efd',
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } }
        }
      })

      this.participationChart = new Chart(partCtx, {
        type: 'bar',
        data: {
          labels: participationData.map(d => d.trek_name),
          datasets: [{
            label: 'Participants Count',
            data: participationData.map(d => d.participants_count),
            backgroundColor: '#198754',
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } }
        }
      })
    },
    async loadTreks() {
      try {
        const res = await fetch(`http://127.0.0.1:5001/api/admin/treks?search=${this.trekSearch}`, { headers: this.getHeaders() })
        if (!res.ok) throw new Error("Failed to fetch treks")
        this.treksList = await res.json()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async loadStaff() {
      try {
        const res = await fetch('http://127.0.0.1:5001/api/admin/staff', { headers: this.getHeaders() })
        if (!res.ok) throw new Error("Failed to fetch staff")
        this.staffList = await res.json()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async loadUsers() {
      try {
        const res = await fetch(`http://127.0.0.1:5001/api/admin/users?search=${this.userSearch}`, { headers: this.getHeaders() })
        if (!res.ok) throw new Error("Failed to fetch users")
        this.usersList = await res.json()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async loadHistory() {
      try {
        const res = await fetch(`http://127.0.0.1:5001/api/admin/bookings?search=${this.historySearch}`, { headers: this.getHeaders() })
        if (!res.ok) throw new Error("Failed to fetch history")
        this.historyList = await res.json()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async saveTrek() {
      this.successMsg = ''
      this.errorMsg = ''
      const isEdit = !!this.trekForm.trek_id
      const url = isEdit 
        ? `http://127.0.0.1:5001/api/admin/treks/${this.trekForm.trek_id}` 
        : 'http://127.0.0.1:5001/api/admin/treks'
      
      try {
        const res = await fetch(url, {
          method: isEdit ? 'PUT' : 'POST',
          headers: this.getHeaders(),
          body: JSON.stringify(this.trekForm)
        })
        const data = await res.json()
        if (!res.ok) throw new Error(data.message || 'Failed to save trek')
        
        this.successMsg = isEdit ? 'Trek updated successfully!' : 'Trek created successfully!'
        this.resetTrekForm()
        this.loadTreks()
        this.loadStats()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    editTrek(trek) {
      this.trekForm = { ...trek }
    },
    async deleteTrek(trek_id) {
      if (!confirm("Are you sure you want to delete this trek route? This will remove all associated bookings.")) return
      try {
        const res = await fetch(`http://127.0.0.1:5001/api/admin/treks/${trek_id}`, {
          method: 'DELETE',
          headers: this.getHeaders()
        })
        if (!res.ok) throw new Error("Failed to delete trek")
        this.successMsg = 'Trek route deleted successfully'
        this.loadTreks()
        this.loadStats()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    resetTrekForm() {
      this.trekForm = {
        trek_id: null,
        trek_name: '',
        trek_location: '',
        trek_difficulty: 'Moderate',
        trek_duration: '1 Day',
        trek_description: '',
        trek_available_slots: 10,
        trek_status: 'Pending',
        start_date: '',
        end_date: '',
        staff_id: null
      }
    },
    async registerStaff() {
      this.successMsg = ''
      this.errorMsg = ''
      try {
        const res = await fetch('http://127.0.0.1:5001/api/admin/staff', {
          method: 'POST',
          headers: this.getHeaders(),
          body: JSON.stringify(this.staffForm)
        })
        const data = await res.json()
        if (!res.ok) throw new Error(data.message || 'Failed to register staff')
        
        this.successMsg = 'Trek staff member registered successfully!'
        this.staffForm = { username: '', email: '', phone_number: '', password: '' }
        this.loadStaff()
        this.loadStats()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async toggleUserStatus(user) {
      try {
        const res = await fetch(`http://127.0.0.1:5001/api/admin/users/${user.user_id}/status`, {
          method: 'PUT',
          headers: this.getHeaders(),
          body: JSON.stringify({ is_active: !user.is_active })
        })
        if (!res.ok) throw new Error("Failed to toggle status")
        this.successMsg = `User status updated successfully.`
        this.loadUsers()
        this.loadStaff()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async triggerReminders() {
      this.jobsLoading = true
      this.remindersLog = []
      try {
        const res = await fetch('http://127.0.0.1:5001/api/jobs/trigger-reminders', {
          method: 'POST',
          headers: this.getHeaders()
        })
        const data = await res.json()
        if (!res.ok) throw new Error(data.message)
        
        this.successMsg = data.message
        this.remindersLog = data.reminders.length ? data.reminders.map(r => ({ message: r.message })) : [{ message: "No upcoming treks starting in the next 3 days found." }]
      } catch (err) {
        this.errorMsg = err.message
      } finally {
        this.jobsLoading = false
      }
    },
    async triggerMonthlyReport() {
      this.jobsLoading = true
      this.monthlyReportUrl = ''
      try {
        const res = await fetch('http://127.0.0.1:5001/api/jobs/trigger-monthly-report', {
          method: 'POST',
          headers: this.getHeaders()
        })
        const data = await res.json()
        if (!res.ok) throw new Error(data.message)
        
        this.successMsg = data.message
        this.monthlyReportUrl = data.report_url
      } catch (err) {
        this.errorMsg = err.message
      } finally {
        this.jobsLoading = false
      }
    }
  }
}
</script>

<style scoped>
.btn-xs {
  padding: 0.15rem 0.4rem;
  font-size: 0.75rem;
  border-radius: 0.2rem;
}
</style>
