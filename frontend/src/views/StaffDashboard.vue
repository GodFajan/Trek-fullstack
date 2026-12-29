<template>
  <div class="container mt-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h3 class="mb-0">Staff Dashboard</h3>
        <small class="text-muted" v-if="staff.name">Welcome, {{ staff.name }} ({{ staff.email }})</small>
      </div>
      <button @click="logout" class="btn btn-outline-danger btn-sm">Logout</button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <!-- Summary Stats -->
    <div class="row g-3 mb-4">
      <div class="col-md-4">
        <div class="border p-3">
          <div>Assigned Treks</div>
          <h4>{{ stats.ass_treks }}</h4>
        </div>
      </div>
      <div class="col-md-4">
        <div class="border p-3">
          <div>Open Treks</div>
          <h4>{{ stats.open_treks }}</h4>
        </div>
      </div>
      <div class="col-md-4">
        <div class="border p-3">
          <div>Total Participants</div>
          <h4>{{ stats.total_part }}</h4>
        </div>
      </div>
    </div>

    <!-- Assigned Treks Table -->
    <h4 class="mb-3">Assigned Treks</h4>
    <table class="table table-bordered table-sm mb-4">
      <thead>
        <tr>
          <th>ID</th>
          <th>Name</th>
          <th>Location</th>
          <th>Difficulty</th>
          <th>Days</th>
          <th>Slots</th>
          <th>Participants</th>
          <th>Dates</th>
          <th>Status</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="t in treks" :key="t.trek_id">
          <td>{{ t.trek_id }}</td>
          <td>{{ t.trek_name }}</td>
          <td>{{ t.location }}</td>
          <td>{{ t.difficulty }}</td>
          <td>{{ t.duration_days }}</td>
          <td>{{ t.available_slots }}</td>
          <td>{{ t.participants_count }}</td>
          <td>{{ t.start_date }} to {{ t.end_date }}</td>
          <td>{{ t.status }}</td>
          <td>
            <button @click="manageTrek(t.trek_id)" class="btn btn-outline-primary btn-sm me-1">Manage</button>
            <button
              v-if="t.status !== 'Completed'"
              @click="markCompleted(t.trek_id)"
              class="btn btn-outline-success btn-sm"
            >
              Complete
            </button>
          </td>
        </tr>
        <tr v-if="treks.length === 0">
          <td colspan="10" class="text-center">No assigned treks.</td>
        </tr>
      </tbody>
    </table>

    <!-- Manage Selected Trek & Participants -->
    <div v-if="selectedTrek" class="border p-3 mb-5">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h5 class="mb-0">Manage: {{ selectedTrek.trek_name }}</h5>
        <button @click="selectedTrek = null" class="btn btn-outline-secondary btn-sm">Close</button>
      </div>

      <form @submit.prevent="updateTrek" class="row g-2 align-items-end mb-4">
        <div class="col-md-4">
          <label class="form-label">Available Slots</label>
          <input v-model="editForm.Aslots" type="number" min="0" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-4">
          <label class="form-label">Status</label>
          <select v-model="editForm.stype" class="form-select form-select-sm" required>
            <option value="Open">Open</option>
            <option value="Closed">Closed</option>
            <option value="Completed">Completed</option>
          </select>
        </div>
        <div class="col-md-4">
          <button type="submit" class="btn btn-success btn-sm">Update Trek</button>
        </div>
      </form>

      <h6>Participants ({{ participants.length }})</h6>
      <table class="table table-bordered table-sm mb-0">
        <thead>
          <tr>
            <th>Booking ID</th>
            <th>Name</th>
            <th>Email</th>
            <th>Phone</th>
            <th>Booked On</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in participants" :key="p.booking_id">
            <td>{{ p.booking_id }}</td>
            <td>{{ p.name }}</td>
            <td>{{ p.email }}</td>
            <td>{{ p.phone }}</td>
            <td>{{ p.booking_date }}</td>
            <td>{{ p.booking_status }}</td>
          </tr>
          <tr v-if="participants.length === 0">
            <td colspan="6" class="text-center">No participants booked yet.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const error = ref('')
const message = ref('')
const staff = ref({})
const stats = ref({ ass_treks: 0, open_treks: 0, total_part: 0 })
const treks = ref([])

const selectedTrek = ref(null)
const participants = ref([])
const editForm = ref({ Aslots: 0, stype: 'Open' })

const authHeaders = () => ({
  headers: { Authorization: `Bearer ${localStorage.getItem('access_token')}` }
})

const fetchDashboard = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:5000/staff_login', authHeaders())
    staff.value = res.data.t2_user
    stats.value = {
      ass_treks: res.data.ass_treks,
      open_treks: res.data.open_treks,
      total_part: res.data.total_part
    }
    treks.value = res.data.trek_data
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load staff dashboard'
  }
}

const manageTrek = async (trekId) => {
  error.value = ''
  message.value = ''
  try {
    const res = await axios.get(`http://127.0.0.1:5000/staff_mng/${trekId}`, authHeaders())
    selectedTrek.value = res.data.t
    participants.value = res.data.participants
    editForm.value = {
      Aslots: res.data.t.available_slots,
      stype: res.data.t.status
    }
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load trek details'
  }
}

const updateTrek = async () => {
  error.value = ''
  message.value = ''
  try {
    const res = await axios.post(
      `http://127.0.0.1:5000/staff_mng/${selectedTrek.value.trek_id}`,
      editForm.value,
      authHeaders()
    )
    message.value = res.data.message
    fetchDashboard()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to update trek'
  }
}

const markCompleted = async (trekId) => {
  error.value = ''
  message.value = ''
  try {
    const res = await axios.post(`http://127.0.0.1:5000/mark_completed/${trekId}`, {}, authHeaders())
    message.value = res.data.message
    selectedTrek.value = null
    fetchDashboard()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to mark trek completed'
  }
}

const logout = () => {
  localStorage.removeItem('access_token')
  localStorage.removeItem('role')
  router.push('/login')
}

onMounted(fetchDashboard)
</script>