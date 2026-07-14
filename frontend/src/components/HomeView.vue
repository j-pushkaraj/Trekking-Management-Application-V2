<template>
  <div class="home-container">
    <div class="card p-5 text-center shadow-sm">
      <h1 class="display-6 fw-bold">Trekking Management Application</h1>
      <p class="lead mt-3">
        A simple portal for Admin, Staff, and Trekkers to organize and book trekking expeditions.
      </p>
      <hr class="my-4">
      <div class="d-grid gap-2 d-md-flex justify-content-md-center">
        <router-link to="/register" class="btn btn-primary btn-lg px-4 me-md-2">Sign Up</router-link>
        <router-link to="/login" class="btn btn-secondary btn-lg px-4">Login</router-link>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'HomeView'
}
</script>

<style scoped>
.home-container {
  background-image: url('../assets/trekking_bg.png');
  background-size: cover;
  background-position: center;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.card {
  max-width: 600px;
  width: 100%;
}
</style>
