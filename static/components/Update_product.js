export default {
    template : `
    <div style="display:flex">
    
        <div class="imgcontainer" style="margin: auto;">
            <img src="./static/gif/login2.gif" width="100%" height="100%" alt="Avatar" class="avatar">
        </div>
        <div  class=' d-flex justify-content-center my-4 mx-auto' style="font-family: cursive;font-weight: 200; margin-top: 10vh;border-radius: 20%; margin-left: 75vh; width:70%; background-image: radial-gradient( circle farthest-corner at 10% 20%,  rgba(222,168,248,1) 0%, rgba(168,222,248,1) 21.8%, rgba(189,250,205,1) 35.6%, rgba(243,250,189,1) 52.9%, rgba(250,227,189,1) 66.8%, rgba(248,172,172,1) 90%, rgba(254,211,252,1) 99.7% );">
            <div>

                <div class='text-danger'><h4>{{error}}</h4></div>

                <div class=" mb-4 ">
                    <label for="product_name" class="col-sm-4 col-form-label">product_name</label>
                    <div class="col-sm-10">
                    <input type="product_name" class="form-control text-center" id="product_name" v-model="credentials.product_name" autocomplete="product_name" >
                    </div>
                </div>  

                <div class=" mb-4 ">
                    <label for="product_image" class="col-sm-4 col-form-label">product_image</label>
                    <div class="col-sm-10">
                    <input type=file accept="image/*" class="form-control text-center" id="product_image" @change="onFileChange" autocomplete="product_image" >
                    </div>
                </div> 

                <div class=" mb-4 ">
                    <label for="manufacture_date" class="col-sm-4 col-form-label">Manufacture_date</label>
                    <div class="col-sm-10">
                    
                    <input type="date" class="form-control text-center" id="manufacture_date" v-model="credentials.manufacture_date"autocomplete="manufacture_date" >
                    <span style = " font-size: 12px;">current mfg date : {{ formatDate(credentials.manufacture_date) }}</span>
                    </div>
                </div>   

    
                <div class=" mb-4 ">
                    <label for="expiry_date" class="col-sm-4 col-form-label">expiry_date </label>
                    <div class="col-sm-10">
                    <input type="date" class="form-control text-center" id="expiry_date" v-model="credentials.expiry_date" autocomplete="expiry_date" >
                    <span style = " font-size: 12px;">current expiry date : {{ formatDate(credentials.expiry_date) }}</span>
                    </div>
                </div>  

                <div class=" mb-4 ">
                    <label for="rate" class="col-sm-4 col-form-label">rate </label>
                    <div class="col-sm-10">
                    <input type="rate" class="form-control text-center" id="rate" v-model="credentials.rate" autocomplete="rate" >
                    </div>
                </div>  
                <div class=" mb-4 ">
                    <label for="unit" class="col-sm-4 col-form-label">unit </label>
                    <div class="col-sm-10">
                    <input type="unit" class="form-control text-center" id="unit" v-model="credentials.unit" autocomplete="unit" >
                    </div>
                </div>  

                <div class=" mb-4 ">
                    <label for="product_count" class="col-sm-4 col-form-label">product_count </label>
                    <div class="col-sm-10">
                    <input type="product_count" class="form-control text-center" id="product_count" v-model="credentials.product_count" autocomplete="product_count" >
                    </div>
                </div>
                        
                <div class = "mb-1 text-center" >
                <button type="submit" class="btn btn-primary" @click='Update_product()' style="background: linear-gradient(to right, rgba(234, 11, 11, 0.723), rgba(39, 172, 63, 0.5));"> Submit </button>
                </div>
            
            </div>
            </div>
            <div class="imgcontainer" style="margin: auto;">
                <img src="./static/gif/login3.gif" width="100%" height="50%" alt="Avatar" class="avatar">
            </div>
        </div>`,

    data() {
        return {
            credentials: {
                product_name : " ",
                product_image : " ",
                manufacture_date : " ",
                expiry_date : " ",
                rate : " ",
                unit : " ",
                product_count : " ",
            } ,
            error: null,
            token: localStorage.getItem('access_token'),
            id: localStorage.getItem('id')
        }
    },

    methods: {
        onFileChange(event) {
            console.log("oooopopopoo")
            const file = event.target.files[0];
            this.credentials.product_image = file;
        },
        removeTimeFromDate(dateString) {
            // Split the string by space
            const parts = dateString.split(' ');
      
            // Remove the last two parts (time and timezone)
            parts.splice(parts.length - 2, 2);
      
            // Join the remaining parts
            return parts.join(' ');},

        formatDate(dateString) {
            const date = new Date(dateString);
            const day = date.getDate();
            const month = date.getMonth() + 1; // January is 0
            const year = date.getFullYear().toString().slice(-2); // Get last two digits of year
      
            // Pad day and month with leading zeros if needed
            const formattedDay = day < 10 ? `0${day}` : day;
            const formattedMonth = month < 10 ? `0${month}` : month;
      
            return `${formattedDay}-${formattedMonth}-${year}`;},


        async Update_product() {
            try{

                const categoryid = this.$route.params.category_id;  
                const productid = this.$route.params.product_id; 

                console.log(categoryid, productid, "lklklklkl")


                const formData = new FormData();


                const formatDate = (date) => {
                    const d = new Date(date);
                    return `${d.getFullYear()}-${('0' + (d.getMonth() + 1)).slice(-2)}-${('0' + d.getDate()).slice(-2)}`;
                };
            
        
                formData.append('product_name', this.credentials.product_name);
                formData.append('manufacture_date', formatDate(this.credentials.manufacture_date));
                formData.append('expiry_date', formatDate(this.credentials.expiry_date));
                formData.append('rate', this.credentials.rate);
                formData.append('unit', this.credentials.unit);
                formData.append('product_count', this.credentials.product_count);
                console.log("hbjhb",formData)
                if (this.credentials.product_image){
                    
                    formData.append('product_image', this.credentials.product_image);
                   
                }
                const res = await fetch(`/api/update_product/${this.id}/${categoryid}/${productid}`, {
                method: 'PUT',
                headers: {
                    'Authorization': `Bearer ${this.token}`,                    
                }, 

                body: formData,
    
                });

                const data = await res.text();
                console.log(res)
                if (!res.ok) {  
                console.error('ffffffffffServer error:', data);  
                this.error = data.message  
                return;
                }
                console.log("mhhhhhhhhhheeeeeoowwww")
                
               
                console.log('uppo', data);
                
                this.$router.go(-1)



            } 
            catch (error) {
                
                console.error('Network error:', error, "meowwww");
    
                // Handle network error (show an alert, update UI, etc.)
            }                
        },
    },
    async mounted() {

        console.log("33333333")
        
        try{   
        const product__id = this.$route.params.product_id; 
        console.log(product__id)
        console.log("111111111")
        const res = await fetch(`/api/product_details/${product__id}`, {
            method: 'GET',
        });
        console.log("applr")
        const data = await res.json().catch((e) => {});
        console.log(data, "NMNMNMN")
        if (res.ok) {
            console.log(res,"ggggggg")
            const d = Object.values(data);
            console.log(d[0].product_name)
            this.credentials.product_name = d[0].product_name || this.credentials.product_name;
            
            this.credentials.manufacture_date = d[0].manufacture_date || this.credentials.manufacture_date;
            this.credentials.expiry_date = d[0].expiry_date || this.credentials.expiry_date;
            this.credentials.rate = d[0].rate || this.credentials.rate;
            this.credentials.unit = d[0].unit || this.credentials.unit;
            this.credentials.product_count = d[0].product_count || this.credentials.product_count;
            
            console.log(d, "fffffffffff")
            
        } else {
            
            this.error =  data.message;
            console.log("msssssmsmsm0", this.error)
        }
        } 

        catch (error) {
            console.error('Network error:', error);
            this.error = 'Network error. Please try again.';
        }
    }

}
