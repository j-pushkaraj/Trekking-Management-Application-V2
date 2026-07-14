<template>
  <div class="container mt-5" style="max-width: 400px;">
    <div class="card p-4 border shadow-sm">
      <h2 class="text-center mb-4">Register</h2>
      
      <div v-if="error" class="alert alert-danger" role="alert">
        {{ error }}
      </div>
      <div v-if="success" class="alert alert-success" role="alert">
        {{ success }}
      </div>

      <form @submit.prevent="handleRegister">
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
          <label for="email" class="form-label">Email</label>
          <input 
            type="email" 
            class="form-control" 
            id="email" 
            v-model="email" 
            required
          />
        </div>
        <div class="mb-3">
          <label for="phone" class="form-label">Phone Number</label>
          <input 
            type="text" 
            class="form-control" 
            id="phone" 
            v-model="phone_number"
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
          <button type="submit" class="btn btn-success" :disabled="loading">
            {{ loading ? 'Registering...' : 'Register' }}
          </button>
        </div>
      </form>
      <div class="text-center mt-3">
        <p class="mb-0">Already have an account? <router-link to="/login">Login</router-link></p>
        <p class="mt-2"><router-link to="/">Back to Home</router-link></p>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'RegisterView',
  data() {
    return {
      username: '',
      email: '',
      phone_number: '',
      password: '',
      error: '',
      success: '',
      loading: false
    }
  },
  methods: {
    async handleRegister() {
      this.error = ''
      this.success = ''
      this.loading = true
      
      try {
        const response = await fetch('http://127.0.0.1:5001/api/register', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            username: this.username,
            email: this.email,
            phone_number: this.phone_number,
            password: this.password
          })
        })
        
        const data = await response.json()
        
        if (!response.ok) {
          throw new Error(data.message || 'Registration failed')
        }
        
        this.success = 'Registration successful! Redirecting to login...'
        setTimeout(() => {
          this.$router.push('/login')
        }, 1500)
        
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
