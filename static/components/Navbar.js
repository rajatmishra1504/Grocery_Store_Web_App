export default {
  template: `
    <nav class="navbar navbar-expand-lg" style="padding: 0px; background-image: linear-gradient( 40.6deg,  rgba(238,58,136,1) 11.2%, rgba(128,202,245,1) 35.1% ); font-family: 'cursive'; font-weight: bold;">
    <div class="container-fluid">
      <a class="navbar-brand" href="#"><h1>City Grocery_store</h1></a>
      <div class="imgcontainer" style="margin: 0px; padding: 0px">
        <img src="./static/gif/gif11.gif" alt="Avatar" class="avatar">
      </div>
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
      </button>
      
      <div style="flex-grow: 0;"class="collapse navbar-collapse justify-content-end"" id="navbarNav">
        <ul class="navbar-nav">


          
          <li class="nav-item" v-if="role === 'admin' && $route.path !== '/Adminhome'">
          <router-link class="nav-link"  to="/Adminhome"><h4> Home </h4></router-link>
          </li>
          
          <li class="nav-item" v-if="role === 'manager' && $route.path !== '/Managerhome'">
          <router-link class="nav-link"  to="/Managerhome"><h4> Home </h4></router-link>
          </li>
          
          <li class="nav-item" v-if="role === 'normal_user' && $route.path !== '/Userhome'">
          <router-link class="nav-link"  to="/Userhome"><h4> Home </h4></router-link>
          </li>
          <li class="nav-item" v-if="role === 'admin'">
          <router-link class="nav-link"  to="/Admin_info"><h4> Admin Info </h4></router-link>
          </li>


          
          <li class="nav-item dropdown" v-if="role === 'admin'">
            <span class="nav-link dropdown-toggle text-center" id="navbarDropdown" data-bs-toggle="dropdown" aria-expanded="false">
              <h4>Category</h4>
            </span>
            <ul class="dropdown-menu" aria-labelledby="navbarDropdown">
              <li><router-link class="dropdown-item" to="/All_category_for_admin"><h4>All categories</h4></router-link></li>
              <li><router-link class="dropdown-item" to="/Approve_category"><h4>Registration requests</h4></router-link></li>
              <li><router-link class="dropdown-item" to="/Cat_update_req"><h4>Update requests</h4></router-link></li>
              <li><router-link class="dropdown-item" to="/Cat_del_req"><h4>Delete requests</h4></router-link></li>
              <!-- Add more category-related options as needed -->
            </ul>
          </li>
          <li v-if="['manager', 'admin', 'normal_user'].includes(role)" class="nav-item dropdown">
            <span class="nav-link dropdown-toggle text-center" id="navbarDropdown" data-bs-toggle="dropdown" aria-expanded="false">
              <h4>Reports</h4>
            </span>
            <ul class="dropdown-menu" aria-labelledby="navbarDropdown">

              <li v-if = "role == 'manager'">
                <p class="dropdown-item nav-link" @click='pro_report'>Products report</p>
                <span v-if='isWaiting'> Waiting... </span>
              </li>
              <li v-if = "role == 'manager'">
                <p class="dropdown-item nav-link" @click='cat_report'>Categories report</p>
                <span v-if='isWaiting'> Waiting... </span>
              </li>
              <li v-if = "role == 'admin'">
                <p class="dropdown-item nav-link" @click='all_pro_report'>Products report</p>
                <span v-if='isWaiting'> Waiting... </span>
              </li>
              <li v-if = "role == 'admin'">
                <p class="dropdown-item nav-link" @click='all_cat_report'>Categories report</p>
                <span v-if='isWaiting'> Waiting... </span>
              </li>
              <li v-if = "role == 'admin'">
                <p class="dropdown-item nav-link" @click='all_man_report'>All managers report</p>
                <span v-if='isWaiting'> Waiting... </span>
              </li>
              <li v-if = "role == 'normal_user'">
                <p class="dropdown-item nav-link" @click='user_all_purchases_report'>Purchase History</p>
                <span v-if='isWaiting'> Waiting... </span>
              </li>
            </ul>
          </li>

          <li class="nav-item" v-if = "role == 'admin'">
            <router-link class="nav-link" to="/Approve_managers"><h4>Approve Manager</h4></router-link>
          </li>
          



          
          <li class="nav-item" v-if = "role == 'manager'">
            <router-link class="nav-link" to="/Add_category"><h4>Add_category</h4></router-link>
          </li>





          <li class="nav-item" v-if = "role == 'normal_user'">
            <router-link class="nav-link" :to="'/cart/' + id"><h4>Cart</h4></router-link>
          </li>


          <li class="nav-item" v-if = "is_logged_in">
            <button class="nav-link" @click='logout'><h4>Logout</h4></button>
          </li>
          <li class="nav-item" v-if="!is_logged_in">
            <router-link class="nav-link" to="/Sign_up"><h4> Register </h4></router-link>
          </li>
          <li class="nav-item" v-if="!is_logged_in">
            <router-link class="nav-link" to="/Login"><h4> Login </h4></router-link>
          </li>
        </ul>
      </div>
    </div>
  </nav>`,

data(){
  return {
    isWaiting: false,
    id: localStorage.getItem('id'),
    role: localStorage.getItem('role'),
    is_logged_in: localStorage.getItem('access_token'),
  }
},
methods: {
  logout(){
    localStorage.removeItem('access_token'),
    localStorage.removeItem('role'),
    this.$router.push({path: '/login'})
  },
  async pro_report() {
    this.isWaiting = true
    const res = await fetch(`/managerwise_product_details_download_csv/${this.id}`)    
    const data = await res.json()
    if (res.ok) {
      const taskId = data['task_id']
      const intv = setInterval(async () => {
        const csv_res = await fetch(`/get_csv/${taskId}`)
        if (csv_res.ok) {
          this.isWaiting = false
          clearInterval(intv)
          window.location.href = `/get_csv/${taskId}`
        }
      }, 1000)
    }
  },

  async cat_report() {
    this.isWaiting = true
    const res = await fetch(`/managerwise_categories_details_download_csv/${this.id}`)    
    const data = await res.json()
    if (res.ok) {
      const taskId = data['task_id']
      const intv = setInterval(async () => {
        const csv_res = await fetch(`/get_csv/${taskId}`)
        if (csv_res.ok) {
          this.isWaiting = false
          clearInterval(intv)
          window.location.href = `/get_csv/${taskId}`
        }
      }, 1000)
    }
  },

  async all_pro_report() {
    this.isWaiting = true
    const res = await fetch(`/All_product_details_download_csv/${this.id}`)    
    const data = await res.json()
    if (res.ok) {
      const taskId = data['task_id']
      const intv = setInterval(async () => {
        const csv_res = await fetch(`/get_csv/${taskId}`)
        if (csv_res.ok) {
          this.isWaiting = false
          clearInterval(intv)
          window.location.href = `/get_csv/${taskId}`
        }
      }, 1000)
    }
  },


  async all_cat_report() {
    this.isWaiting = true
    const res = await fetch(`/All_categories_details_download_csv/${this.id}`)    
    const data = await res.json()
    if (res.ok) {
      const taskId = data['task_id']
      const intv = setInterval(async () => {
        const csv_res = await fetch(`/get_csv/${taskId}`)
        if (csv_res.ok) {
          this.isWaiting = false
          clearInterval(intv)
          window.location.href = `/get_csv/${taskId}`
        }
      }, 1000)
    }
  },

  async all_man_report() {
    this.isWaiting = true
    const res = await fetch(`/All_managers_details_download_csv/${this.id}`)    
    const data = await res.json()
    if (res.ok) {
      const taskId = data['task_id']
      
      const intv = setInterval(async () => {
        const csv_res = await fetch(`/get_csv/${taskId}`)
        if (csv_res.ok) {
          this.isWaiting = false
          clearInterval(intv)
          window.location.href = `/get_csv/${taskId}`
        }
      }, 1000)
    }
  },


  async user_all_purchases_report() {
    this.isWaiting = true

    const purchaseHistory = await fetch(`/check_purchase_history/${this.id}`);
    const t = await purchaseHistory.json();
    t.message
    if (t.message){
      
      const res = await fetch(`/user_all_purchases_report_csv/${this.id}`)    
      const data = await res.json()
      console.log(data)
      if (res.ok) {
        
        const taskId = data['task_id']
        const intv = setInterval(async () => {
          const csv_res = await fetch(`/get_csv/${taskId}`)
          if (csv_res.ok) {
            this.isWaiting = false
            clearInterval(intv)
            window.location.href = `/get_csv/${taskId}`
          }
        }, 1000)}
      

      }
    else {
      alert('Make a purchase to get purchase history report');
      
      this.$router.push({ path: '/Userhome' });
    }
  }
},

mounted() {
  const style = document.createElement('style');
  style.textContent = `
  .dropdown-item {
    background-image: linear-gradient(to right, rgba(4000,100 ,4, 0.5), rgba(8000, 1000, 8000, 0.9));
    font-family: 'cursive';
    font-weight: bold;
    transition: background-color 0.3s ease; /* Adding transition effect */
  }

  .dropdown-item:hover {
    background: linear-gradient(to right, #ff9966, #ff5e62); 
  }`;
  document.head.appendChild(style);
},

}