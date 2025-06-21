export default {
    template: `      
    <div>
        
        <div class="search-container">
            <select  v-model="searchType">
                <option class="dropdown-item" value="">Select Search Type</option>
                <option class="dropdown-item" value="byproductname">Product_name</option>
                <option class="dropdown-item" value="byproductprice">Price_limit</option>
            </select>

            <div v-if="searchType === 'byproductname'">
                <input v-model="productNameSearch" :disabled="!searchType" type="text" placeholder="Search by product Name">
            </div>

            <div v-if="searchType === 'byproductprice'">
                <input v-model="productPriceSearch" :disabled="!searchType" type="text" placeholder="Search by Price_limit">
            </div>

            <button @click="search" :disabled="!searchType">Search</button>
            <button @click="all_categories">All Categories</button>
            <button @click="all_pro">All Products</button>
        </div>
        
        <div class="container" v-if="all_products.length > 0">
            
            <div class="hmm" v-for="product in all_products" :key="product.p_id">
                
                <div v-if="product.product_image_url" >
                    <img :src="product.product_image_url" class="product-image" alt="product Image" />
                </div>

                <div class="details">
                    <span><h2>{{ product.product_name }}</h2></span>
                </div>  
 
                <div class="details">
                    <span><i><b>Price : Rs {{ product.rate }}/{{ product.unit }}</b></i></span>                                      
                </div> 

                <div class="details">
                    <span><i><b> Available quantity : {{ product.product_count }} &nbsp {{ product.unit }}</b></i></span>  
                </div>  

                <div class="details">
                    <span><b><i>Manufacture Date : {{ formatDate(product.manufacture_date) }} </i></b></span>
                </div>
                
                <div class="details">
                    <span><b><i>Expiry Date : {{ formatDate(product.expiry_date) }} </i></b></span>
                </div> 

                <div class="details">
                    <span><b><i>Revenue_generated : {{ product.revenue_generated }}</i></b> </span>
                </div> 
                <div class="details">
                    <span><b><i>cateegory : {{ product.category_name }}</i></b></span>
                </div> 
                
                <div class="details">   
                    <span><router-link  :to="'/Update_product/' + id + '/' + product.category_id + '/' + product.product_id" ><button class="More_Details-button"><b><i> Update </i></b></button></router-link></span>
                    <span><button class="More_Details-button"><b><i> More </i></b></button></span>
                    <span><button class="More_Details-button" @click="removeProduct(id, product.category_id, product.product_id )"><b><i> Delete </i></b></button></span>
                </div>
            </div>
        </div>
        <div v-else style="text-align: center;">
        <p class="error_msg"><h2><b>No products available</b></h2></p>
        <div class="imgcontainer" style="margin: auto;">
          <img src="./static/gif/n2.gif" width="1000vh" height="500vh" alt="Avatar" class="avatar">
        </div>
      </div>
    </div>`,
    data() {
        return {
        searchType: '',
        productNameSearch: "",
        productPriceSearch: -1,
        all_products: [],
        token: localStorage.getItem('access_token'),
        id: localStorage.getItem('id'),
        error: null,
        }
    },
    

    methods: {
        formatDate(dateString) {
          const date = new Date(dateString);
          const day = date.getDate();
          const month = date.getMonth() + 1; // January is 0
          const year = date.getFullYear().toString().slice(-2); // Get last two digits of year
    
          // Pad day and month with leading zeros if needed
          const formattedDay = day < 10 ? `0${day}` : day;
          const formattedMonth = month < 10 ? `0${month}` : month;
    
          return `${formattedDay}-${formattedMonth}-${year}`;
        },
    
        removeTimeFromDate(dateString) {
          // Split the string by space
          const parts = dateString.split(' ');
    
          // Remove the last two parts (time and timezone)
          parts.splice(parts.length - 2, 2);
    
          // Join the remaining parts
          return parts.join(' ');
        },
        async removeProduct(id, category_id, product_id) {
            try {
              console.log(category_id, product_id)
              const res = await fetch(`/api/delete_product/${id}/${category_id}/${product_id}`, {
                method: 'DELETE',
                headers: {
                  'Authorization': `Bearer ${this.token}`,
                },
              });
              const data = await res.text();
              console.log(res, "kkkkkkkkkkkkkk")
              if (!res.ok) {  
                console.error('ffffffffffServer error:', data);              
                return;
              }
              console.log("mhhhhhhhhhheeeeeoowwww")
              
  
              console.log('Delete successful:', data);
              this.$router.go(0)
              
    
            } catch (error) {
              
              console.error('Network error:', error, "meowwww");
    
              // Handle network error (show an alert, update UI, etc.)
            }
          },

        async all_categories(){
            this.$router.go(-1)
        },
        async all_pro(){
            this.$router.go(0)
        },
        async search() {
            try {
                const res = await fetch(`/manager_searched_products/${this.id}`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${this.token}`,
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        p_name: this.productNameSearch,
                        p_rate: this.productPriceSearch,
                    }),
                });
    
                if (res.ok) {
                    const data = await res.json().catch((e) => {});
                    this.all_products = Object.values(data);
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
  
    },

    
    async mounted() {

        try{     
        const res = await fetch(`/api/all_products_by_man/${this.id}`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${this.token}`,
            },
        });

        const data = await res.json().catch((e) => {});
        console.log(data, "NMNMNMN")
        if (res.ok) {
            console.log(res,"ggggggg")
            
            this.all_products =  Object.values(data);
            console.log(this.all_products)
            this.all_products.sort((a, b) => b.product_id - a.product_id);
            console.log(data)
            console.log(this.all_products)
            
        } else {
            
            this.error =  data.message;
            console.log("msssssmsmsm0", this.error)
        }
        } 

        catch (error) {
            console.error('Network error:', error);
            this.error = 'Network error. Please try again.';
        }

        const style = document.createElement('style');
        
        style.textContent = `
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

          .add-product-container {
            display: flex;
            justify-content: center;
            margin-bottom: 20px; /* Adjust margin as needed */
        }
        
        .container .hmm {
            margin-top: 17px;
            margin-left: 25px;
            margin-right: 25px;
        }
        .container  .details {
            font-style: italic;
            
            margin-top: 7px;
            margin-left: 30px;
            margin-right: 30px;
            display: flex;
            justify-content: space-around;
            font-weight: 400;
            align-items: center; /* Align items vertically */

            }
            
        .container .details .span {
            margin-top: 20px;
            margin-left: 20px;
            margin-right: 20px;
            justify-content: space-between;
        }
            
        .container .More_Details-button {
                border-radius: 80%;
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


        
        .container .product-image {
            
            
            display: flex;
            justify-content: center; /* Center horizontally */
            align-items: center; /* Center vertically */
            width: 100%; /* Fill the whole width of the container */
            height: 200px; /* Set a specific height */
            border-radius: 5px; /* Add rounded corners if desired */
            overflow: hidden;
        }
        .container .product-image img {
            
            width: 100%; /* Fill the container's width */
            height: 100%; /* Fill the container's height */
            object-fit: cover; /* Maintain aspect ratio */
        }
        .error_msg{
            margin-top: 10vh;text-align: center;font-size: x-large;font-style:italic;font-fama=ily: cursive;
        }
      `;
      document.head.appendChild(style);
  
    },
}