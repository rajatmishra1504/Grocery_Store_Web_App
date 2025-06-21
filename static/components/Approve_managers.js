export default {
    template: `
      <div>
        <div v-if="error">{{ error }}</div>
        
        <table v-if="all_pending_managers.length > 0" class="styled-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Email</th>
              <th>Name</th>
              <th>Approved</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="manager in all_pending_managers" :key="manager.id">
              <td>{{ manager.id }}</td>
              <td>{{ manager.email }}</td>
              <td>{{ manager.name }}</td>
              <td>{{ manager.active ? 'Yes' : 'No' }}</td>
              <td>
                <button
                  class="btn btn-primary"
                  v-if="!manager.active"
                  @click="approve(manager.id)"
                >
                  Approve
                </button>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-else style="text-align: center;">
        <p class="error_msg" ><h2><b>No pending managers found.</b></h2></p>
        <div class="imgcontainer" style="margin: auto;">
        <img src="./static/gif/n.gif" width="1000vh" height="500vh" alt="Avatar" class="avatar">
        </div>
        </div>
    </div>
    `,
    data() {
      return {
        all_pending_managers: [],
        token: localStorage.getItem('access_token'),
        error: null,
      }
    },
    methods: {
      async approve(id) {

        if (!id){
          console.error('Invalid manager ID');
          this.error = "Invalid request for approval as manager ID doesn\'t exist"
          return;
        }
        const res = await fetch(`/activate/manager/${id}`, {
          headers: {
            'Authorization': `Bearer ${this.token}`,
          },
        })
        const data = await res.json()
        if (res.ok) {
          
          this.all_pending_managers = this.all_pending_managers.filter(manager => manager.id !== id);

        }
      },
    },
    async mounted() {

      try{      
        const res = await fetch('/api/all_pending_managers', {
          headers: {
              'Authorization': `Bearer ${this.token}`,
          },
        });

        
        if (res.ok) {

          const data = await res.json().catch((e) => {});
          console.log(data);          
          this.all_pending_managers = Object.values(data);
        } else {
          const errorText = await res.text(); // Capture the non-JSON error response
          console.log('Server error:', errorText);
          this.error =  errorText.message;
        }
      } 

      catch (error) {
          console.error('Network error:', error);
          this.error = 'Network error. Please try again.';
      }
      const style = document.createElement('style');
      style.textContent = `
        .styled-table {
          width: 100%;
          border-collapse: collapse;
          margin: 25px 0;
          font-size: 18px;
          text-align: left;
          background: linear-gradient(to right, rgba(484, 11, 1, 0.723), rgba(0, 172, 63, 0.5));
        }

        .styled-table th, .styled-table td {
          padding: 12px 15px;
          border-bottom: 1px solid #ddd;
        }

        .styled-table th {
          background: linear-gradient(to right, #ff7e5f, #feb47b);
          color: white;
        }

        .styled-table tbody tr:hover {
          background-color: rgba(0, 0, 0, 0.1);
        }
        .btn-gradient { /* New class for gradient button */
        background: linear-gradient(to right, rgba(234, 11, 11, 0.723), rgba(39, 172, 63, 0.5)) !important;
        color: white;
        /* Add any other button styles as needed */
        }

        .error_msg{
          margin-top: 10vh;text-align: center;font-size: x-large;font-style:italic;font-fama=ily: cursive;
      }

      `;
      document.head.appendChild(style);
  },
};



  