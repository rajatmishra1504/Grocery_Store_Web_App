export default {
    template: `      
    <div>
        <div class="search-container">
            <select  v-model="searchType">
                <option class="dropdown-item" value="">Select Search Type</option>
                <option class="dropdown-item" value="byCategory">Search by Category</option>
                <option class="dropdown-item" value="byTags">Search by Tags</option>
            </select>

            <div v-if="searchType === 'byCategory'">
                <input v-model="categoryNameSearch" :disabled="!searchType" list="categoryOptions" type="text" placeholder="Search by Category Name">
                <datalist id="categoryOptions">
                    <option v-for="option in categoryOptions" :value="option">{{ option }}</option>
                </datalist>
            </div>

            <div v-if="searchType === 'byTags'">
                <input v-model="categoryTagsSearch" :disabled="!searchType" type="text" placeholder="Search by Tags">
            </div>

            <button @click="search" :disabled="!searchType">Search</button>


            <button @click="all_categories">All Categories</button>
           
            <span><router-link  :to="'/All_product_of_particular_manager/'"><button><i> All Products </i></button></router-link></span>
            
        </div>
        



        <div class="container" v-if="all_category_by_man.length > 0">

            <div   v-for="category in all_category_by_man" :key="category.c_id">
                <div v-if="category.category_image_url" >
                    <img :src="category.category_image_url" class="category-image" alt="Category Image" />
                    
                </div>
                <div style="display: flex;justify-content: center;margin-left: 20px;">
                    <div><h2>{{ category.category_name }}</h2></div>
                </div>  


                <div style="display: flex;justify-content: center;margin-left: 20px;">
                    <span v-if="category.denied_approval"><b><i>Registration Denied</i></b></span>
                    <span v-else-if="category.category_is_approved"><b><i>Registration Approved</i></b></span></span>
                    <span v-else><b><i>yet to be Approved</i></b></span></span>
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
                    <span><b><i>Product_counts : {{ category.current_no_of_product }}</i></b></span>
                    <span><b><i>Revenue : {{ category.current_revenue_generated }}</i></b></span>    
                </div> 


                <div style="margin-bottom: 50px;" class="details">   
                    <span v-if="!category.denied_approval"><router-link  :to="'/Update_category/' + id + '/' + category.category_id"><button class="More_Details-button"><b><i> Update </i></b></button></router-link></span>
                    <span v-if="!category.denied_approval"><router-link  :to="'/Products_of_cat/' + id + '/' + category.category_name"><button class="More_Details-button"><b><i> More </i></b></button></router-link></span>
                    <span v-if="category.denied_approval"><button class="More_Details-button" @click="showDenialReason(category.category_id)"><b><i> Reason of denial </i></b></button></span>
                    <span v-if="category.denied_approval"><b><i> 🙄 </i></b></span>
                    <span><button class="More_Details-button" @click="removeCategoryRequest(category.category_id )"><b><i> Delete </i></b></button></span>
                </div>

            </div>
        </div>
        <div v-else style="text-align: center;">
        <p class="error_msg"><h2><b>No categories to show</b></h2></p>
        <div class="imgcontainer" style="margin: auto;">
          <img src="./static/gif/n2.gif" width="1000vh" height="500vh" alt="Avatar" class="avatar">
        </div>
      </div>
    </div>`,
    
    data() {
        return {
        searchType: '',
        categoryNameSearch: "",
        categoryTagsSearch: "",
        all_category_by_man: [],
        token: localStorage.getItem('access_token'),
        id: localStorage.getItem('id'),
        error: null,
        categoryOptions: ['Baby Care', 'Baking Ingredients', 'Beverages', 'Bread and Bakery', 'Breakfast Foods','Canned Goods', 'Cereal and Granola', 'Cheese and Dairy', 'Cleaning Supplies', 'Coffee and Tea','Condiments and Sauces', 'Confectionery', 'Cooking Oils and Sprays', 'Deli and Prepared Foods','Eggs and Egg Substitutes', 'Ethnic Foods', 'Fish and Seafood', 'Flour and Baking Mixes','Frozen Desserts', 'Frozen Foods', 'Fruits', 'Grains, Rice, and Pasta', 'Herbs and Spices',
        'Household Essentials', 'Ice Cream and Sorbet', 'Juice and Drink Mixes', 'Meat', 'Nuts_and_Seeds','Organic Foods', 'Paper Products', 'Pasta and Noodles', 'Personal Care', 'Pet Food and Supplies','Pickles and Olives', 'Prepared Meals', 'Produce', 'Salad Dressings', 'Snacks', 'Soup and Broth','Spreads and Jams', 'Sugar and Sweeteners', 'Tofu and Meat Alternatives', 'Vegetables', 'Vinegar','Vitamins and Supplements', 'Water and Seltzer', 'Wine and Beer', 'Yogurt and Cultured Dairy','Ziploc Bags and Containers', 'Special Dietary Needs (Gluten-Free, Vegan, etc.)'],
        }
    },
    methods: {
        async removeCategoryRequest(category_id) {
          try {
            console.log(category_id)
            const res = await fetch(`/delete_category_request/${category_id}`, {
              method: 'PUT',
              headers: {
                'Authorization': `Bearer ${this.token}`,
              },
            });
            const data = await res.text();
            if (!res.ok) {  
              console.error('Server error:', data);              
              return;
            }
            alert("Delete request successfully sent to admin.In case to denial of request, you will be updated through email shortly")
            console.log('Delete successful:', data);
            this.$router.go(0)
            
  
          } catch (error) {
            
            console.error('Network error:', error, "meowwww");
          }
        },

        async showDenialReason(c_id) {
            try {
              const res = await fetch(`/get_reg_denial_reason/${c_id}`, {
                headers: {
                  'Authorization': `Bearer ${this.token}`,
                },
              });
        
              if (res.ok) {
                const data = await res.json();
                const denialReason = data.denial_reason;
                alert(`Denial Reason: ${denialReason}`);
              } else {
                console.error('Failed to fetch denial reason');
              }
            } catch (error) {
              console.error('Error fetching denial reason:', error);
            }
          },
          async search() {
            try {
                const res = await fetch(`/manager_searched_categories/${this.id}`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${this.token}`,
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        c_name: this.categoryNameSearch,
                        c_tags: this.categoryTagsSearch,
                    }),
                });
    
                if (res.ok) {
                    const data = await res.json().catch((e) => {});
                    this.all_category_by_man = Object.values(data);
                } else {
                    const errorText = await res.text();
                    console.log('Server error:', errorText);
                    this.error = errorText.message;
                }
            } catch (error) {
                console.error('Network error:', error);
                this.error = 'Network error. Please try again.';
            }
        },
        async all_categories(){
            this.$router.go(0)
        },
        

      },
    async mounted() {

        
        
        try{      
        const res = await fetch('/api/categories_by_role', {
            headers: {
                'Authorization': `Bearer ${this.token}`,
            },
        });

        
        if (res.ok) {

            const data = await res.json().catch((e) => {});
                    
            this.all_category_by_man = Object.values(data);
            this.all_category_by_man.sort((a, b) => b.category_id - a.category_id);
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

        .error_msg{
          margin-top: 10vh;text-align: center;font-size: x-large;font-style:italic;font-fama=ily: cursive;
      }
      .search-container {
          
          font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
          
          display: flex;
          justify-content: center;
          align-items: center;
          margin-bottom: 20px;
      }
      
      .search-container select,
      .search-container input[type='text'],
      .search-container button {
          border-radius: 25%;
          margin-left: 5px;
          font-weight: bold;
          font-style: italic;
          background-image: radial-gradient( circle 369px at -2.9% 12.9%,  rgba(247,234,163,1) 0%, rgba(236,180,238,0.56) 46.4%, rgba(163,203,247,1) 100.7% );
          
      }
        body{
            background-image: linear-gradient(to right, rgba(1, 175, 771, 0.549), rgba(582, 995, 28, 0.5));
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

        .container  .details {
            font-style: italic;
            
            margin-top: 20px;
            margin-left: 20px;
            margin-right: 20px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            font-weight: 400;
            align-items: center; /* Align items vertically */

            }
            
        .container .details .span {
            margin-top: 20px;
            margin-left: 50vh;
            margin-right: 20px;
            margin-bottom: 20px;
            display: flex;
            justify-content: space-between;
        }
            
        .container .More_Details-button {
                border-radius: 30%;
                margin : 20px;
                text-align: center;
                background-image: linear-gradient(to right, rgba(246, 1, 148, 0.723), rgba(5, 47, 106, 0.5));
                color: black; 
                flex: 1; /* Add flex: 1 to allow buttons to take up equal space */
                margin: 0 15px; /* Adjust margin for spacing between buttons */
                text-decoration: none; /* Remove underline from all <a> tags within .details */
                box-sizing: border-box;
                
            
        }

        .container .category-info {
            display: flex;
            align-items: center;
        }
        
        .container .category-info h2 {
            margin-right: 10px;
        }


        .container .category-image {
            
            
            display: flex;
            justify-content: center; /* Center horizontally */
            align-items: center; /* Center vertically */
            width: 100%; /* Fill the whole width of the container */
            height: 200px; /* Set a specific height */
            border-radius: 5px; /* Add rounded corners if desired */
            overflow: hidden;
        }
        .container .category-image img {
            
            width: 100%; /* Fill the container's width */
            height: 100%; /* Fill the container's height */
            object-fit: cover; /* Maintain aspect ratio */
        }


      `;
      document.head.appendChild(style);
  
    },
}