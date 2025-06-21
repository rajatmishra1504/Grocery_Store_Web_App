export default {
    template: `      
      <div>
        <div v-if="error">{{ error }}</div>
        
        <div class="container" v-if="all_category.length > 0">
        
          <div   v-for="category in all_category" :key="category.category_id">
            
            <div v-if="category.category_img_url" >
                <img :src="category.category_img_url" class="category-image" alt="Category Image" />
            </div>
  
            <div class="details">
                <div><h2>{{ category.category_name }}</h2></div>
            </div>  
  
            <div class="details">
                <span><b><i> About : {{ category.category_description }}</i></b></span>                    
            </div>
            <div class="details">
                <span><b><i>Tags : {{ category.category_tags }}</i></b> </span>                    
            </div>   
            <div class="details">
            <span>
                <b><i>Archived : {{ category.category_visibility ? 'No' : 'Yes' }}</i></b>
            </span>
            </div>
            <div class="details">   
                <span><button class="More_Details-button" @click="approve(category.id, category.category_id)"><b><i>Approve</i></b></button></span>
                <span><router-link :to="'/Denial_update_cat/' + category.id"><button class="More_Details-button"><b><i> Deny </i></b></button></router-link></span>
            </div>
  
          </div>
        </div>
        
        <div v-else style="text-align: center;">
          <p class="error_msg"><h2><b>No categories with update request.</b></h2></p>
          <div class="imgcontainer" style="margin: auto;">
            <img src="./static/gif/n.gif" width="1000vh" height="500vh" alt="Avatar" class="avatar">
          </div>
        </div>
      </div>`,
  
    
    
  
      
      data() {
        return {
          role: localStorage.getItem('role'),
          all_category: [],
          token: localStorage.getItem('access_token'),
          id: localStorage.getItem('id'),
          error: null,
          
        }
      },
      methods: {
        async approve(id, c_id) {
          try {
            const res = await fetch(`/Approve_update_category/${id}/${c_id}`, {
              headers: {
                'Authorization': `Bearer ${this.token}`,
              },
            });
            
            console.log(res)
            if (!res.ok) {
              
              const data = await res.text();                
              console.error('Server error:', data);
              return;
            }
            console.log("meeeeeoowwww")
            const data = await res.json();
            console.log('Approval successful:', data.message);
            this.$router.go(0)
            
  
          } catch (error) {
            
            console.error('Network error:', error, "meowwww");
  
            // Handle network error (show an alert, update UI, etc.)
          }
        },
      },
      async mounted() {
  
          
          
        try{      
          const res = await fetch('/show_cat_update_req', {
              headers: {
                  'Authorization': `Bearer ${this.token}`,
              },
          });
  
          
          if (res.ok) {
  
              const data = await res.json().catch((e) => {});
               console.log(data, "heeeeeeeeeehehehe")       
              this.all_category = Object.values(data);
              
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
          body{
              background-image: linear-gradient(to right, rgba(647, 75, 171, 0.549), rgba(82, 195, 208, 0.5));
          }
          .container{
              font-family:'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
              
              margin: 0px, 0px, 0px, 0px;
              
              padding: 0px;
              display: flex;
              flex-wrap: wrap;
              justify-content: space-between;
              box-shadow: 0px 0px 5px rgba(0, 0, 0, 0.1);
            }
            .container .show-card {
              background-image: linear-gradient(to right, rgba(10, 189, 221, 0.549), rgba(255, 0, 204, 0.5));
              background-color: rgb(221, 186, 186);
              border-radius: 5px;
              box-shadow: 10px 100px 5px rgba(0, 0, 10, 0.1);
              width: 30%;
              margin: 10px;
              padding: 20px;
              box-sizing: border-box;
          }
          .container .show-card:hover {
              box-shadow: 0px 0px 10px rgba(0, 0, 0, 0.2);
              }
          .container .button:hover {
              color: rgb(218, 20, 195);
              
              box-shadow: 0px 0px 10px rgba(12, 12, 12, 0.2);
              
          }
          .container .show-card h2 {
              margin: 0;
              font-size: 1.5rem;
              font-weight: bold;
              }
              
          .container .show-card p {
              margin: 0px;
              font-size: 1rem;
              }
              
              
          .container .show-card .Rating {
              color: green;
              }
              
          .container .show-card .details {
              font-style: italic;
              margin-top: 8px;
              
              display: flex;
              justify-content: space-between;
              font-weight:900;
              }
              
          .container .show-card .details span {
              font-size: 0.8rem;
              }
              
          .container .More_Details-button {
                  
                  border-radius: 80%;
                  text-align: center;
                  background-image: linear-gradient(to right, rgba(246, 1, 148, 0.723), rgba(5, 47, 106, 0.5));
          }
  
          .container .category-info {
              display: flex;
              align-items: center;
          }
          
          .container .category-info h2 {
              margin-right: 10px;
          }
  
  
          
          .container .category-image img {
              max-width: 100px;
              max-height: 100px;
              border-radius: 50%;
          }
          .error_msg{
            margin-top: 10vh;text-align: center;font-size: x-large;font-style:italic;font-fama=ily: cursive;
          }
  
        `;
        document.head.appendChild(style);
  
      },
      
      
  }
  
  
  
    