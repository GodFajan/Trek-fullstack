<template>
  <div class="container mt-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h3>Admin Dashboard</h3>
      <button @click="logout" class="btn btn-outline-danger btn-sm">Logout</button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <!-- Summary Stats -->
    <div class="row g-3 mb-4">
      <div class="col-md-3">
        <div class="border p-3">
          <div>Total Treks</div>
          <h4>{{ stats.t_treks }}</h4>
        </div>
      </div>
      <div class="col-md-3">
        <div class="border p-3">
          <div>Active Users</div>
          <h4>{{ stats.t_users }}</h4>
        </div>
      </div>
      <div class="col-md-3">
        <div class="border p-3">
          <div>Active Staff</div>
          <h4>{{ stats.t_staffs }}</h4>
        </div>
      </div>
      <div class="col-md-3">
        <div class="border p-3">
          <div>Total Bookings</div>
          <h4>{{ stats.total_bookings }}</h4>
        </div>
      </div>
    </div>

    <!-- Trek Management Header & Search -->
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h4>Treks</h4>
      <button @click="openAddForm" class="btn btn-primary btn-sm">
        {{ showForm ? 'Close Form' : '+ Add Trek' }}
      </button>
    </div>

    <div class="d-flex gap-2 mb-3">
      <input
        v-model="searchQuery"
        @keyup.enter="searchTreks"
        type="text"
        class="form-control form-control-sm"
        placeholder="Search by trek name or location..."
      />
      <button @click="searchTreks" class="btn btn-secondary btn-sm">Search</button>
      <button @click="resetSearch" class="btn btn-outline-secondary btn-sm">Reset</button>
    </div>

    <!-- Add / Edit Trek Form -->
    <form v-if="showForm" @submit.prevent="saveTrek" class="border p-3 mb-4">
      <h5 class="mb-3">{{ editingId ? 'Edit Trek' : 'Add New Trek' }}</h5>
      <div class="row g-2">
        <div class="col-md-4">
          <label class="form-label">Trek Name</label>
          <input v-model="form.tname" type="text" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-4">
          <label class="form-label">Location</label>
          <input v-model="form.lname" type="text" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-4">
          <label class="form-label">Difficulty</label>
          <select v-model="form.dfclty" class="form-select form-select-sm" required>
            <option value="Easy">Easy</option>
            <option value="Moderate">Moderate</option>
            <option value="Hard">Hard</option>
          </select>
        </div>
        <div class="col-md-3">
          <label class="form-label">Slots</label>
          <input v-model="form.slots" type="number" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-3">
          <label class="form-label">Staff ID</label>
          <input v-model="form.s_id" type="number" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-3">
          <label class="form-label">Start Date</label>
          <input v-model="form.str_date" type="date" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-3">
          <label class="form-label">End Date</label>
          <input v-model="form.end_date" type="date" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-3">
          <label class="form-label">Status</label>
          <select v-model="form.stype" class="form-select form-select-sm" required>
            <option value="Open">Open</option>
            <option value="Closed">Closed</option>
            <option value="Completed">Completed</option>
          </select>
        </div>
      </div>
      <button type="submit" class="btn btn-success btn-sm mt-3">
        {{ editingId ? 'Update Trek' : 'Save Trek' }}
      </button>
    </form>

    <!-- Treks Table -->
    <table class="table table-bordered table-sm">
      <thead>
        <tr>
          <th>ID</th>
          <th>Name</th>
          <th>Location</th>
          <th>Difficulty</th>
          <th>Days</th>
          <th>Slots</th>
          <th>Staff ID</th>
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
          <td>{{ t.ass_staff_id }}</td>
          <td>{{ t.start_date }} to {{ t.end_date }}</td>
          <td>{{ t.status }}</td>
          <td>
            <button @click="editTrek(t)" class="btn btn-outline-primary btn-sm me-1">Edit</button>
            <button @click="deleteTrek(t.trek_id)" class="btn btn-outline-danger btn-sm">Delete</button>
          </td>
        </tr>
        <tr v-if="treks.length === 0">
          <td colspan="10" class="text-center">No treks found.</td>
        </tr>
      </tbody>
    </table>
    <!-- Staff & User Management -->
    <hr class="my-4" />
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h4>Users &amp; Staff</h4>
      <button @click="showStaffForm = !showStaffForm" class="btn btn-primary btn-sm">
        {{ showStaffForm ? 'Close Form' : '+ Add Staff' }}
      </button>
    </div>

    <!-- Add Staff Form -->
    <form v-if="showStaffForm" @submit.prevent="addStaff" class="border p-3 mb-4">
      <h5 class="mb-3">Add New Staff</h5>
      <div class="row g-2">
        <div class="col-md-4">
          <label class="form-label">Name</label>
          <input v-model="staffForm.name" type="text" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-4">
          <label class="form-label">Email</label>
          <input v-model="staffForm.email" type="email" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-4">
          <label class="form-label">Password</label>
          <input v-model="staffForm.password" type="password" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-6">
          <label class="form-label">Phone</label>
          <input v-model="staffForm.phone" type="text" class="form-control form-control-sm" required />
        </div>
        <div class="col-md-6">
          <label class="form-label">Address</label>
          <input v-model="staffForm.address" type="text" class="form-control form-control-sm" required />
        </div>
      </div>
      <button type="submit" class="btn btn-success btn-sm mt-3">Save Staff</button>
    </form>

    <!-- Search & Filter Users -->
    <div class="d-flex gap-2 mb-3">
      <input
        v-model="userSearchQuery"
        @keyup.enter="searchUsers"
        type="text"
        class="form-control form-control-sm"
        placeholder="Search by name or email..."
      />
      <select v-model="roleFilter" @change="searchUsers" class="form-select form-select-sm" style="max-width: 150px;">
        <option value="">All Roles</option>
        <option value="Staff">Staff</option>
        <option value="User">User</option>
      </select>
      <button @click="searchUsers" class="btn btn-secondary btn-sm">Search</button>
      <button @click="resetUserSearch" class="btn btn-outline-secondary btn-sm">Reset</button>
    </div>

    <!-- Users & Staff Table -->
    <table class="table table-bordered table-sm mb-5">
      <thead>
        <tr>
          <th>ID</th>
          <th>Name</th>
          <th>Email</th>
          <th>Phone</th>
          <th>Role</th>
          <th>Status</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="u in users" :key="u.user_id">
          <td>{{ u.user_id }}</td>
          <td>{{ u.name }}</td>
          <td>{{ u.email }}</td>
          <td>{{ u.phone }}</td>
          <td>{{ u.role }}</td>
          <td>{{ u.status }}</td>
          <td>
            <template v-if="u.role !== 'Admin'">
              <button
                v-if="u.status !== 'active'"
                @click="approveUser(u.user_id)"
                class="btn btn-outline-success btn-sm me-1"
              >
                Approve
              </button>
              <button
                v-if="u.status !== 'blacklisted'"
                @click="blacklistUser(u.user_id)"
                class="btn btn-outline-warning btn-sm me-1"
              >
                Blacklist
              </button>
              <button
                @click="rejectUser(u.user_id)"
                class="btn btn-outline-danger btn-sm"
              >
                Reject
              </button>
            </template>
            <span v-else class="text-muted">—</span>
          </td>
        </tr>
        <tr v-if="users.length === 0">
          <td colspan="7" class="text-center">No users found.</td>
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
const stats = ref({ t_treks: 0, t_users: 0, t_staffs: 0, total_bookings: 0 })
const treks = ref([])
const searchQuery = ref('')

const showForm = ref(false)
const editingId = ref(null)
const form = ref({
  tname: '',
  lname: '',
  dfclty: 'Easy',
  stype: 'Open',
  slots: 10,
  s_id: '',
  str_date: '',
  end_date: ''
})

const authHeaders = () => ({
  headers: { Authorization: `Bearer ${localStorage.getItem('access_token')}` }
})

const fetchStats = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:5000/admin_login', authHeaders())
    stats.value = res.data
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load stats'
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
  if (!searchQuery.value.trim()) return fetchTreks()
  try {
    const res = await axios.get(`http://127.0.0.1:5000/search_treks?q=${searchQuery.value}`, authHeaders())
    treks.value = res.data.treks
  } catch (err) {
    error.value = err.response?.data?.message || 'Search failed'
  }
}

const resetSearch = () => {
  searchQuery.value = ''
  fetchTreks()
}

const openAddForm = () => {
  if (showForm.value) {
    showForm.value = false
    editingId.value = null
    return
  }
  editingId.value = null
  form.value = { tname: '', lname: '', dfclty: 'Easy', stype: 'Open', slots: 10, s_id: '', str_date: '', end_date: '' }
  showForm.value = true
}

const editTrek = (t) => {
  editingId.value = t.trek_id
  form.value = {
    tname: t.trek_name,
    lname: t.location,
    dfclty: t.difficulty,
    stype: t.status,
    slots: t.available_slots,
    s_id: t.ass_staff_id,
    str_date: t.start_date,
    end_date: t.end_date
  }
  showForm.value = true
}

const saveTrek = async () => {
  error.value = ''
  message.value = ''
  try {
    const url = editingId.value
      ? `http://127.0.0.1:5000/edit_trek/${editingId.value}`
      : 'http://127.0.0.1:5000/trek_add'

    const res = await axios.post(url, form.value, authHeaders())
    message.value = res.data.message
    showForm.value = false
    editingId.value = null
    fetchTreks()
    fetchStats()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to save trek'
  }
}

const deleteTrek = async (id) => {
  error.value = ''
  message.value = ''
  try {
    const res = await axios.delete(`http://127.0.0.1:5000/delete_trek/${id}`, authHeaders())
    message.value = res.data.message
    fetchTreks()
    fetchStats()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to delete trek'
  }
}

const logout = () => {
  localStorage.removeItem('access_token')
  localStorage.removeItem('role')
  router.push('/login')
}

const users = ref([])
const userSearchQuery = ref('')
const roleFilter = ref('')
const showStaffForm = ref(false)
const staffForm = ref({
  name: '',
  email: '',
  password: '',
  phone: '',
  address: ''
})

const fetchUsers = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:5000/all_staffs_users', authHeaders())
    users.value = res.data.all_u
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load users'
  }
}

const searchUsers = async () => {
  const params = new URLSearchParams()
  if (userSearchQuery.value.trim()) params.append('q', userSearchQuery.value.trim())
  if (roleFilter.value) params.append('role', roleFilter.value)

  if (!params.toString()) return fetchUsers()

  try {
    const res = await axios.get(`http://127.0.0.1:5000/search_users?${params.toString()}`, authHeaders())
    users.value = res.data.users
  } catch (err) {
    error.value = err.response?.data?.message || 'User search failed'
  }
}

const resetUserSearch = () => {
  userSearchQuery.value = ''
  roleFilter.value = ''
  fetchUsers()
}

const addStaff = async () => {
  error.value = ''
  message.value = ''
  try {
    const res = await axios.post('http://127.0.0.1:5000/add_staff', staffForm.value, authHeaders())
    message.value = res.data.message
    showStaffForm.value = false
    staffForm.value = { name: '', email: '', password: '', phone: '', address: '' }
    fetchUsers()
    fetchStats()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to add staff'
  }
}

const approveUser = async (id) => {
  error.value = ''
  message.value = ''
  try {
    const res = await axios.post(`http://127.0.0.1:5000/approve/${id}`, {}, authHeaders())
    message.value = res.data.message
    fetchUsers()
    fetchStats()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to approve user'
  }
}

const blacklistUser = async (id) => {
  error.value = ''
  message.value = ''
  try {
    const res = await axios.post(`http://127.0.0.1:5000/blacklist/${id}`, {}, authHeaders())
    message.value = res.data.message
    fetchUsers()
    fetchStats()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to blacklist user'
  }
}

const rejectUser = async (id) => {
  error.value = ''
  message.value = ''
  try {
    const res = await axios.delete(`http://127.0.0.1:5000/reject/${id}`, authHeaders())
    message.value = res.data.message
    fetchUsers()
    fetchStats()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to reject user'
  }
}

onMounted(() => {
  fetchStats()
  fetchTreks()
  fetchUsers()
})

</script>