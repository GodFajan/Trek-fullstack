<template>
    <div class = 'container mt-5' style = 'max-width: 400px;'>
        <h3 class = 'mb-3'>Login</h3>

        <div v-if = "error" class = 'alert alert-danger'>{{ error }}</div>

        <form @submit.prevent = "handleLogin">
            <div class = 'mb-3'>
                <label class = 'form-label'>Email</label>
                <input v-model = "email" type = 'email' class = 'form-control' required>
            </div>
            <div class = 'mb-3'>
                <label class = 'form-label'>Password</label>
                <input v-model = "password" type = 'password' class = 'form-control' required>
            </div>
            <button type = 'submit' class = 'btn btn-primary'>Login</button>
        </form>

        <p class = 'mt-3'>New User <router-link to = '/register'>Register here</router-link></p>

    </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';

const email = ref('');
const password = ref('');
const error = ref('');
const router = useRouter();

const handleLogin = async () => {
    error.value = ''
    try {
        const res = await axios.post('http://127.0.0.1:5000/login', {
            email: email.value,
            password: password.value
        });

        localStorage.setItem('access_token', res.data.access_token);
        localStorage.setItem('role', res.data.role);

        if(res.data.role === "Admin"){
            router.push('/admin_dashboard');
        }else if(res.data.role === "Staff"){
            router.push('/staff_dashboard');
        }else if(res.data.role === "User"){
            router.push('/user_dashboard');
        }

    } catch (err) {
        error.value = err.response?.data?.message || 'Login Failed.';
    }
};  
</script>