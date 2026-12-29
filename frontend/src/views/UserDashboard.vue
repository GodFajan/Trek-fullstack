<template>
  <div class="container mt-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h3 class="mb-0">User Dashboard</h3>
        <small class="text-muted" v-if="user.name">Welcome, {{ user.name }} ({{ user.email }})</small>
      </div>
      <div class="d-flex gap-2">
        <button @click="toggleProfile" class="btn btn-outline-secondary btn-sm">
          {{ showProfile ? 'Close Profile' : 'Edit Profile' }}
        </button>
        <button @click="logout" class="btn btn-outline-danger btn-sm">Logout</button>
      </div>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <!-- Edit Profile Form -->
    <form v-if="showProfile" @submit.prevent="updateProfile" class="border p-3 mb-4">
      <h5 class="mb-3">Edit Profile</h5>
      <div class="row g-2">
        <div class="col-md-4">
          <label class="form-label">Name</label>
          <input v-model="profileForm.name" type="text" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-4">
          <label class="form-label">Phone</label>
          <input v-model="profileForm.phone" type="text" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-4">
          <label class="form-label">Address</label>
          <input v-model="profileForm.address" type="text" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-4">
          <label class="form-label">New Password (optional)</label>
          <input v-model="profileForm.password" type="password" class="form-control form-control-sm"
            placeholder="Leave blank to keep current" />
        </div>
      </div>
      <button type="submit" class="btn btn-success btn-sm mt-3">Save Changes</button>
    </form>

    <!-- Available Treks & Search -->
    <h4 class="mb-3">Available Treks</h4>
    <div class="d-flex gap-2 mb-3">
      <input v-model="searchQuery" @keyup.enter="searchTreks" type="text" class="form-control form-control-sm"
        placeholder="Search by trek name or location..." />
      <select v-model="difficultyFilter" @change="searchTreks" class="form-select form-select-sm"
        style="max-width: 150px;">
        <option value="">All Difficulties</option>
        <option value="Easy">Easy</option>
        <option value="Moderate">Moderate</option>
        <option value="Hard">Hard</option>
      </select>
      <button @click="searchTreks" class="btn btn-secondary btn-sm">Search</button>
      <button @click="resetSearch" class="btn btn-outline-secondary btn-sm">Reset</button>
    </div>

    <table class="table table-bordered table-sm mb-5">
      <thead>
        <tr>
          <th>ID</th>
          <th>Name</th>
          <th>Location</th>
          <th>Difficulty</th>
          <th>Days</th>
          <th>Slots</th>
          <th>Dates</th>
          <th>Status</th>
          <th>Action</th>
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
          <td>{{ t.start_date }} to {{ t.end_date }}</td>
          <td>{{ t.status }}</td>
          <td>
            <button v-if="t.status === 'Open' && t.available_slots > 0" @click="bookTrek(t.trek_id)"
              class="btn btn-primary btn-sm">
              Book
            </button>
            <span v-else class="text-muted">Unavailable</span>
          </td>
        </tr>
        <tr v-if="treks.length === 0">
          <td colspan="9" class="text-center">No available treks found.</td>
        </tr>
      </tbody>
    </table>

    <!-- My Bookings -->
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h4 class="mb-0">My Bookings ({{ bookings.length }})</h4>
      <button @click="expCsv" class="btn btn-outline-success btn-sm">Export CSV</button>
    </div>
    <table class="table table-bordered table-sm mb-5">
      <thead>
        <tr>
          <th>Booking ID</th>
          <th>Trek</th>
          <th>Location</th>
          <th>Difficulty</th>
          <th>Dates</th>
          <th>Booked On</th>
          <th>Booking Status</th>
          <th>Trek Status</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="b in bookings" :key="b.booking_id">
          <td>{{ b.booking_id }}</td>
          <td>{{ b.trek_name }}</td>
          <td>{{ b.location }}</td>
          <td>{{ b.difficulty }}</td>
          <td>{{ b.start_date }} to {{ b.end_date }}</td>
          <td>{{ b.booking_date }}</td>
          <td>{{ b.booking_status }}</td>
          <td>{{ b.trek_status }}</td>
        </tr>
        <tr v-if="bookings.length === 0">
          <td colspan="8" class="text-center">You have not booked any treks yet.</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const error = ref('')
const message = ref('')
const user = ref({})
const bookings = ref([])
const treks = ref([])

const searchQuery = ref('')
const difficultyFilter = ref('')

const showProfile = ref(false)
const profileForm = ref({ name: '', phone: '', address: '', password: '' })

const authHeaders = () => ({
  headers: { Authorization: `Bearer ${localStorage.getItem('access_token')}` }
})

const fetchUserDashboard = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:5000/user_login', authHeaders())
    user.value = res.data.t1_user
    bookings.value = res.data.my_bookings
    profileForm.value = {
      name: res.data.t1_user.name,
      phone: res.data.t1_user.phone,
      address: res.data.t1_user.address,
      password: ''
    }
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load user dashboard'
  }
}

const fetchTreks = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:5000/all_treks', authHeaders())
    treks.value = res.data.all_t
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load treks'
  }
}

const searchTreks = async () => {
  const params = new URLSearchParams()
  if (searchQuery.value.trim()) params.append('q', searchQuery.value.trim())
  if (difficultyFilter.value) params.append('difficulty', difficultyFilter.value)

  if (!params.toString()) return fetchTreks()

  try {
    const res = await axios.get(`http://127.0.0.1:5000/search_treks?${params.toString()}`, authHeaders())
    treks.value = res.data.treks
  } catch (err) {
    error.value = err.response?.data?.message || 'Search failed'
  }
}

const resetSearch = () => {
  searchQuery.value = ''
  difficultyFilter.value = ''
  fetchTreks()
}

const bookTrek = async (trekId) => {
  error.value = ''
  message.value = ''
  try {
    const res = await axios.post(`http://127.0.0.1:5000/book_trek/${trekId}`, {}, authHeaders())
    message.value = res.data.message
    fetchUserDashboard()
    fetchTreks()
  } catch (err) {
    error.value = err.response?.data?.message || 'Booking failed'
  }
}

const toggleProfile = () => {
  showProfile.value = !showProfile.value
}

const updateProfile = async () => {
  error.value = ''
  message.value = ''
  try {
    const res = await axios.put('http://127.0.0.1:5000/edit_profile', profileForm.value, authHeaders())
    message.value = res.data.message
    showProfile.value = false
    fetchUserDashboard()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to update profile'
  }
}

const logout = () => {
  localStorage.removeItem('access_token')
  localStorage.removeItem('role')
  router.push('/login')
}

const expCsv = async () => {
  error.value = ''
  message.value = 'Exporting CSV...'
  try {
    const r = await axios.post('http://127.0.0.1:5000/export_csv', {}, authHeaders())
    const tid = r.data.tid

    const iv = setInterval(async () => {
      const res = await axios.get(`http://127.0.0.1:5000/download_csv/${tid}`, {
        ...authHeaders(),
        responseType: 'blob'
      })

      if (res.status === 200) {
        clearInterval(iv)
        const url = window.URL.createObjectURL(res.data)
        const a = document.createElement('a')
        a.href = url
        a.download = 'my_bookings.csv'
        a.click()
        message.value = 'CSV downloaded successfully'
      }
    }, 1000)
  } catch (err) {
    error.value = err.response?.data?.message || 'Export failed'
  }
}

onMounted(() => {
  fetchUserDashboard()
  fetchTreks()
})
</script>