<template>
    <div class = 'container mt-5' style = 'max-width: 400px;'>
        <h3 class = 'mb-3'>Register</h3>

        <div v-if = "error" class = 'alert alert-danger'>{{ error }}</div>

        <form @submit.prevent = "handleRegister">
            <div class = 'mb-3'>
                <label class = 'form-label'>Name</label>
                <input v-model = "name" type = 'text' class = 'form-control' required>
            </div>
            <div class = 'mb-3'>
                <label class = 'form-label'>Email</label>
                <input v-model = "email" type = 'email' class = 'form-control' required>
            </div>      
            <div class = 'mb-3'>
                <label class = 'form-label'>Password</label>
                <input v-model = "password" type = 'password' class = 'form-control' required>
            </div>
            <div class = 'mb-3'>
                <label class = 'form-label'>Phone</label>
                <input v-model = "phone" type = 'text' class = 'form-control' required>
            </div>
            <div class = 'mb-3'>
                <label class = 'form-label'>Address</label>
                <input v-model = "address" type = 'text' class = 'form-control' required>
            </div>  
            <button type = 'submit' class = 'btn btn-primary w-100'>Register</button>
        </form>

        <p class = 'mt-3'>Already have an account? <router-link to = '/login'>Login</router-link></p>

    </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const name = ref('')
const email = ref('')
const password = ref('')
const phone = ref('')
const address = ref('')
const error = ref('')
const success = ref('')
const router = useRouter()



const handleRegister = async () => {
    error.value = ''
    success.value = ''
    try {
        const res = await axios.post('http://127.0.0.1:5000/register', {
            name: name.value,
            email: email.value,
            password: password.value,
            phone: phone.value,
            address: address.value
        })
        success.value = res.data.message 
        setTimeout(() => {
            router.push('/login')
        }, 1000)
    } catch (err) {
        error.value = err.response?.data?.message || 'Registration Failed.'
    }
}
</script>