<template>
  <div class="container mt-5" style="max-width: 400px;">
    <div class="card p-4 border shadow-sm">
      <h2 class="text-center mb-4">Login</h2>
      
      <div v-if="error" class="alert alert-danger" role="alert">
        {{ error }}
      </div>

      <form @submit.prevent="handleLogin">
        <div class="mb-3">
          <label for="username" class="form-label">Username</label>
          <input 
            type="text" 
            class="form-control" 
            id="username" 
            v-model="username" 
            required
          />
        </div>
        <div class="mb-3">
          <label for="password" class="form-label">Password</label>
          <input 
            type="password" 
            class="form-control" 
            id="password" 
            v-model="password" 
            required
          />
        </div>
        <div class="d-grid gap-2">
          <button type="submit" class="btn btn-primary" :disabled="loading">
            {{ loading ? 'Logging in...' : 'Login' }}
          </button>
        </div>
      </form>
      <div class="text-center mt-3">
        <p class="mb-0">Don't have an account? <router-link to="/register">Sign Up</router-link></p>
        <p class="mt-2"><router-link to="/">Back to Home</router-link></p>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'LoginView',
  data() {
    return {
      username: '',
      password: '',
      error: '',
      loading: false
    }
  },
  methods: {
    async handleLogin() {
      this.error = ''
      this.loading = true
      
      try {
        const response = await fetch('http://127.0.0.1:5001/api/login', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            username: this.username,
            password: this.password
          })
        })
        
        const data = await response.json()
        
        if (!response.ok) {
          throw new Error(data.message || 'Login failed')
        }
        
        // Save token to localStorage
        localStorage.setItem('token', data.access_token)
        
        // Decode JWT to get the user's role
        const payloadBase64 = data.access_token.split('.')[1]
        const payloadJson = atob(payloadBase64)
        const payload = JSON.parse(payloadJson)
        
        const role = payload.role
        localStorage.setItem('role', role)
        localStorage.setItem('username', this.username)
        
        // Redirect based on role
        if (role === 'admin') {
          this.$router.push('/admin')
        } else if (role === 'staff') {
          this.$router.push('/staff')
        } else {
          this.$router.push('/user')
        }
        
      } catch (err) {
        this.error = err.message
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
</style>
