export default {
    template : `
    <div>
            
        <div class='text-danger'><h4>{{error}}</h4></div>

        <div id="container">

            <div class="left_container">
                <div class="details"><h2><i> Category Detail </i></h2></div>
                <div class="details" v-if="category.category_image_url" >
                    <img :src="category.category_image_url" class="category-image" alt="Category Image" />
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
                    <span><b><i>Product_counts : {{ category.current_no_of_product }}</i></b></span>
                </div>
                <div class="details">
                    <span><b><i>Revenue : {{ category.current_revenue_generated }}</i></b></span>
                </div> 
            </div>
        
            <div class = "right_container">
                <div class="deta"><h2><i> Reason of denial </i></h2></div>
                <div class=" deta mb-4 ">
                    <label for="denialReason"><b><i>Denial Reason:</i></b></label>
                    <div class="details col-sm-10"><textarea id= "reason" name="reason" rows="15" cols="60" v-model="credentials.msg"></textarea></div>
                </div>

                <div class = "mb-1 text-center" >
                    <span><button class="More_Details-button" @click='Denial_reg' ><b><i>Submit</i></b></button></span>
                    <span><button class="More_Details-button" @click="$router.back()"><b><i> Go back</i></b></button> </span>
                </div>
            </div>        
        </div>
    </div>`,

    data() {
        return {
            c_id : this.$route.params.c_id,
            category : [],
            credentials: {
                msg : null,
            } ,
            error: null,
        }
    },

    methods: {
        async Denial_reg() {
            try{

                const res = await fetch(`/Denial_reg/${this.c_id}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type' : 'application/json',
                    }, 
                    body: JSON.stringify(this.credentials),

                })

                const data = await res.json();
                
                if (res.ok) {
                    this.$router.go(-1)
                } 
                else {
                    const errorResponse = await res.json().catch(() => {}); // Capture the non-JSON error response
                    this.error = errorResponse.message;
                    console.error('Server error:', errorResponse.message);
                    }                    
            } catch (error) {
                console.error('Network error:', error);
                this.error = 'Network error. Please try again.';
                // Handle network error
                }
                

        },
    },
    async mounted() {

            
            
        try{  
        const c_id = this.$route.params.c_id;    
        const res = await fetch(`/api/category_details/${this.c_id}`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${this.token}`,
            },
        });

        
        if (res.ok) {

            const data = await res.json().catch((e) => {});
            console.log(data, "heeeeeeeeeehehehe")       
            this.category = data;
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
            background-image: linear-gradient(to right, rgba(8000, 1000, 8000, 0.9), rgba(4000,100 ,4, 0.5));
        }
        #container{
            font-family:'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            min-height: 80vh;

            
            
            padding: 0px;
            display: flex;
            justify-content: space-between;
            
            

          }
        .left_container{
            width: 40vw;
            font-family:'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            
            margin: 20px, 20px, 20px, 20px;
            
            padding: 0px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            box-shadow: 0px 0px 5px rgba(0, 0, 0, 0.1);
        }
        .right_container{
            width: 60vw;
            
            font-family:'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;           
            margin: 20px, 20px, 20px, 20px;
           
            
            
            
            
            box-shadow: 0px 0px 5px rgba(0, 0, 0, 0.1);
        }
        #reason{text-align: center;
            font-family:'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-image: linear-gradient(to right, rgba(4000,100 ,4, 0.5), rgba(8000, 1000, 8000, 0.9));}

        .deta{
            dispaly: flex;
            margin-left: 100px;
            margin-right: 100px;
            margin-top: 10px;
            margin-bottom: 10px;
            text-align: center;
           
        }

        .details {
            font-style: italic;
            
            text-align: center;
            margin-left: 100px;
            margin-right: 100px;
            margin-top: 10px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            font-weight: 400;
            align-items: center; /* Align items vertically */

            }
            
            
        .More_Details-button {
                border-radius: 70%;
                margin : 20px;
                text-align: center;
                background: linear-gradient(to right, rgba(234, 11, 11, 0.723), rgba(39, 172, 63, 0.5));
                color: black; 
                flex: 1; /* Add flex: 1 to allow buttons to take up equal space */
                margin: 0 15px; /* Adjust margin for spacing between buttons */
                box-sizing: border-box;
                
            
        }


        .category-image {
            
            
            display: flex;
            justify-content: center; /* Center horizontally */
            align-items: center; /* Center vertically */
            width: 100%; /* Fill the whole width of the container */
            height: 200px; /* Set a specific height */
            border-radius: 5px; /* Add rounded corners if desired */
            overflow: hidden;
        }
        .category-image img {
            
            width: 100%; /* Fill the container's width */
            height: 100%; /* Fill the container's height */
            object-fit: cover; /* Maintain aspect ratio */
        }


      `;
      document.head.appendChild(style);
  
    },
}