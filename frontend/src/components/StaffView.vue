<template>
  <div>
    <!-- Navigation Bar -->
    <nav class="navbar navbar-dark bg-dark px-3 mb-4">
      <span class="navbar-brand mb-0 h1">TrekBound Staff Dashboard</span>
      <button @click="logout" class="btn btn-outline-light btn-sm">Logout</button>
    </nav>

    <div class="container mt-4 pb-5">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h2>My Assigned Treks</h2>
        <button @click="loadAssignedTreks" class="btn btn-outline-primary btn-sm">Refresh List</button>
      </div>

      <!-- Alerts -->
      <div v-if="successMsg" class="alert alert-success alert-dismissible fade show" role="alert">
        {{ successMsg }}
        <button type="button" class="btn-close" @click="successMsg = ''"></button>
      </div>
      <div v-if="errorMsg" class="alert alert-danger alert-dismissible fade show" role="alert">
        {{ errorMsg }}
        <button type="button" class="btn-close" @click="errorMsg = ''"></button>
      </div>

      <!-- Treks Table -->
      <div class="card border shadow-sm mb-4">
        <div class="card-body p-0">
          <div class="table-responsive">
            <table class="table table-striped table-hover mb-0 align-middle">
              <thead class="table-light">
                <tr>
                  <th>Trek ID</th>
                  <th>Name</th>
                  <th>Location</th>
                  <th>Difficulty</th>
                  <th>Dates</th>
                  <th>Available Slots</th>
                  <th>Registered Users</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="t in assignedTreks" :key="t.trek_id" :class="{'table-info': selectedTrek && selectedTrek.trek_id === t.trek_id}">
                  <td>{{ t.trek_id }}</td>
                  <td>{{ t.trek_name }}</td>
                  <td>{{ t.trek_location }}</td>
                  <td>{{ t.trek_difficulty }}</td>
                  <td>{{ t.start_date }} to {{ t.end_date }}</td>
                  <td>{{ t.trek_available_slots }}</td>
                  <td>{{ t.registered_count }}</td>
                  <td>
                    <span class="badge" :class="t.trek_status === 'Open' ? 'bg-success' : t.trek_status === 'Completed' ? 'bg-primary' : 'bg-secondary'">
                      {{ t.trek_status }}
                    </span>
                  </td>
                  <td>
                    <button class="btn btn-sm btn-primary" @click="selectTrek(t)">Manage</button>
                  </td>
                </tr>
                <tr v-if="assignedTreks.length === 0">
                  <td colspan="9" class="text-center py-4 text-muted">No treks have been assigned to you yet.</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Manage Selected Trek Area -->
      <div class="row g-4" v-if="selectedTrek">
        <!-- Update Slots & Status Form -->
        <div class="col-md-5">
          <div class="card border shadow-sm">
            <div class="card-header bg-light">
              <h5 class="mb-0">Update Trek Details: {{ selectedTrek.trek_name }}</h5>
            </div>
            <div class="card-body">
              <form @submit.prevent="updateTrek">
                <div class="mb-3">
                  <label for="slots" class="form-label">Available Slots</label>
                  <input 
                    type="number" 
                    id="slots" 
                    class="form-control" 
                    v-model="editForm.trek_available_slots" 
                    required 
                    min="0"
                  />
                </div>
                <div class="mb-3">
                  <label for="status" class="form-label">Trek Status</label>
                  <select id="status" class="form-select" v-model="editForm.trek_status" required>
                    <option value="Pending">Pending</option>
                    <option value="Approved">Approved</option>
                    <option value="Open">Open</option>
                    <option value="Closed">Closed</option>
                    <option value="Started">Started</option>
                    <option value="Completed">Completed</option>
                  </select>
                </div>
                <button type="submit" class="btn btn-success me-2" :disabled="updating">
                  {{ updating ? 'Updating...' : 'Save Changes' }}
                </button>
                <button type="button" class="btn btn-secondary" @click="selectedTrek = null">
                  Close Form
                </button>
              </form>
            </div>
          </div>
        </div>

        <!-- Participants List -->
        <div class="col-md-7">
          <div class="card border shadow-sm">
            <div class="card-header bg-light">
              <h5 class="mb-0">Registered Participants ({{ participants.length }})</h5>
            </div>
            <div class="card-body p-0">
              <div class="table-responsive">
                <table class="table table-sm table-striped mb-0 align-middle">
                  <thead>
                    <tr>
                      <th>User ID</th>
                      <th>Username</th>
                      <th>Email</th>
                      <th>Phone</th>
                      <th>Booking Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="p in participants" :key="p.booking_id">
                      <td>{{ p.user_id }}</td>
                      <td>{{ p.username }}</td>
                      <td>{{ p.email }}</td>
                      <td>{{ p.phone_number || 'N/A' }}</td>
                      <td>
                        <span class="badge" :class="p.booking_status === 'Booked' ? 'bg-primary' : p.booking_status === 'Completed' ? 'bg-success' : 'bg-danger'">
                          {{ p.booking_status }}
                        </span>
                      </td>
                    </tr>
                    <tr v-if="participants.length === 0">
                      <td colspan="5" class="text-center py-3 text-muted">No users have booked this trek yet.</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>

    </div>
  </div>
</template>

<script>
export default {
  name: 'StaffView',
  data() {
    return {
      assignedTreks: [],
      selectedTrek: null,
      participants: [],
      editForm: {
        trek_available_slots: 0,
        trek_status: ''
      },
      successMsg: '',
      errorMsg: '',
      updating: false
    }
  },
  mounted() {
    this.loadAssignedTreks()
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
    async loadAssignedTreks() {
      try {
        const res = await fetch('http://127.0.0.1:5001/api/staff/treks', { headers: this.getHeaders() })
        if (!res.ok) throw new Error("Failed to load treks")
        this.assignedTreks = await res.json()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async selectTrek(trek) {
      this.selectedTrek = trek
      this.editForm.trek_available_slots = trek.trek_available_slots
      this.editForm.trek_status = trek.trek_status
      
      // Load participants
      try {
        const res = await fetch(`http://127.0.0.1:5001/api/staff/treks/${trek.trek_id}/participants`, { headers: this.getHeaders() })
        if (!res.ok) throw new Error("Failed to fetch participant list")
        this.participants = await res.json()
      } catch (err) {
        this.errorMsg = err.message
      }
    },
    async updateTrek() {
      this.successMsg = ''
      this.errorMsg = ''
      this.updating = true

      try {
        const res = await fetch(`http://127.0.0.1:5001/api/staff/treks/${this.selectedTrek.trek_id}`, {
          method: 'PUT',
          headers: this.getHeaders(),
          body: JSON.stringify(this.editForm)
        })
        const data = await res.json()
        if (!res.ok) throw new Error(data.message || 'Failed to update trek details')

        this.successMsg = 'Trek updated successfully!'
        
        // Refresh everything
        await this.loadAssignedTreks()
        // Re-select to update UI numbers
        const updatedTrek = this.assignedTreks.find(t => t.trek_id === this.selectedTrek.trek_id)
        if (updatedTrek) {
          this.selectTrek(updatedTrek)
        } else {
          this.selectedTrek = null
        }
      } catch (err) {
        this.errorMsg = err.message
      } finally {
        this.updating = false
      }
    }
  }
}
</script>

<style scoped>
</style>
