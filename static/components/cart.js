export default {
    name: 'cart', 
    template: `      
    <div>  


        <div v-if="error">{{ error }}</div>
        
        <div class="container" v-if="cartItems.length > 0">
        

            <div class="hmm" v-for="item in cartItems" :key="item.p_id">
                <span class="details"><h2>{{ item.product_name }}</h2></span>
                <div v-if="item.product_image_url" >
                    <img :src="item.product_image_url" class="product-image" alt="product Image" />
                </div>

                <div class="details">
                    <span><i><b>category : {{item.category_name}}</b></i></span>
                </div>  
 
                <div class="details">
                    <span><i><b>Rate : {{ formatAmount(item.rate) }}/{{ item.unit }}</b></i></span>                                     
                </div> 
                <div class="details">
                    <span><i><b>Selected Quantity : {{ item.quantity }}</b></i></span>                                     
                </div> 
                <div v-if="item.quantity > item.product_count">
                    Selected quantity exceeds available stock.
                </div>
                <div class="details">
                    <span><i><b> Amount : {{ formatAmount(item.price) }}</b></i></span>
                </div> 
                    <button class="More_Details-button" @click="removeFromCart(item.product_id, item.quantity  )">Remove from Cart</button> 
                </div>


        </div>

        <div v-else style="text-align: center;">
        <p class="error_msg"><h2><b>Cart is empty.</b></h2></p>
        <div class="imgcontainer" style="margin: auto;">
          <img src="./static/gif/cart1.gif" width="1000vh" height="500vh" alt="Avatar" class="avatar">
        </div>
      </div>
        <div class="below-container"  v-if="cartItems.length > 0">
            <div><b><i>Total Amount: {{ formatAmount(totalAmount) }}</i></b></div>
        </div>
        <div class="below-container">
            <span v-if="cartItems.length > 0">
            <button class="More_Details-button" :disabled="outOfStock" @click="purchase()">
                <b> Buy </b>
            </button>
            </span>
            <span>
            <button class="More_Details-button" @click="$router.back()">
                <b>Go back</b>
            </button>
            </span>
        </div>

    </div>`,
    data() {
        return {
            cartItems: [],
            token: localStorage.getItem('access_token'),
            id: localStorage.getItem('id'),
            error: null,
            totalAmount: 0,
        }
    },
    computed: {
        outOfStock() {
          return this.cartItems.some(item => item.quantity > item.product_count);
        }
      },
    methods : {


        formatAmount(amount) {
            return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' }).format(amount);
          },
        
        async removeFromCart(productId,quantity) {
            try {

                const res = await fetch(`/remove_from_cart/${this.id}/${productId}/${quantity}`, {
                    method: 'DELETE',
                    headers: {
                        Authorization: `Bearer ${this.token}`,
                    },
                });
                if (res.ok) {
                    // Reload cart items after removing the product
                    this.$router.go(0)
                } else {
                    const errorData = await res.json().catch(() => {});
                    this.error = errorData.message;
                    console.error('Error removing product:', this.error);
                }
            } 
            catch (error) {
                console.error('Network error:', error);
                this.error = 'Network error. Please try again.';
            }
        },

        async calculateTotalAmount() {
            // Calculate total amount from cart items
            this.totalAmount = this.cartItems.reduce((total, item) => {
                return total + item.price;
            }, 0);
        },

        async purchase() {
            try {
                let insufficientStock = [];
                for (let i = 0; i < this.cartItems.length; i++) {
                    if (this.cartItems[i].product_count < this.cartItems[i].quantity) {
                        insufficientStock.push(this.cartItems[i].product_id);
                    }
                }
        
                if (insufficientStock.length > 0) {
                    this.$router.go(0);
                } else {
                    const res = await fetch(`/purchase/${this.id}`, {
                        method: 'POST',
                        headers: {
                            Authorization: `Bearer ${this.token}`,
                        },
                    });
        
                    if (res.ok) {
                        const data = await res.json();
                        console.log("purchased", data);
                        alert("Purchased");
                        this.$router.back();
                    } else {
                        const errorData = await res.json().catch(() => {});
                        this.error = errorData.message;
                        console.error('Error purchasing:', this.error);
                    }
                }
            } catch (error) {
                console.error('Network error:', error);
                this.error = 'Network error. Please try again.';
            }
        }
        
    },
    
    async mounted() {
          try {
            console.log(this.$route.name)
            const res = await fetch(`/cart_details/${this.id}`, {
              method: 'GET',
              headers: {
                Authorization: `Bearer ${this.token}`,
              },
            });
            const data = await res.json().catch((e) => {});
            console.log(data, "NMNMNMN")
            if (res.ok) {
                console.log(res,"ggggggg")

                this.cartItems =  Object.values(data);
                console.log(data)
                console.log(this.cartItems)

                await this.calculateTotalAmount();
                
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
            
        .span {
            margin-top: 20px;
            margin-left: 20px;
            margin-right: 20px;
            justify-content: space-between;
        }
            
        .More_Details-button {
                border-radius: 80%;
                margin : 20px 20px 20px 20px;
                text-align: center;
                background-image: linear-gradient(to right, rgba(246, 1, 148, 0.723), rgba(5, 47, 106, 0.5));
                color: black;
                flex: 1; /* Add flex: 1 to allow buttons to take up equal space */
                text-decoration: none; /* Remove underline from all <a> tags within .details */
                box-sizing: border-box;
                
            
        }



        
        .container .product-image {
            
            
            display: flex;
            justify-content: center; /* Center horizontally */
            align-items: center; /* Center vertically */
            width: 100%; /* Fill the whole width of the container */
            height: 100px; /* Set a specific height */
            border-radius: 5px; /* Add rounded corners if desired */
            overflow: hidden;
        }
        .container .product-image img {
            
            width: 100%; /* Fill the container's width */
            height: 100%; /* Fill the container's height */
            object-fit: cover; /* Maintain aspect ratio */
        }
        .below-container {
            
            display: flex;
            justify-content: center;
            
            margin-top: 10px; /* Adjust margin as needed */
            /* Additional styles for the element */
          }
        .error_msg{
            margin-top: 10vh;text-align: center;font-size: x-large;font-style:italic;font-fama=ily: cursive;
        }
      `;
      document.head.appendChild(style);
  
    },
}

    

    
