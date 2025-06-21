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
                <input type="date" class="form-control text-center" id="manufacture_date" v-model="credentials.manufacture_date" autocomplete="manufacture_date" >
                </div>
            </div>   

 
            <div class=" mb-4 ">
                <label for="expiry_date" class="col-sm-4 col-form-label">expiry_date </label>
                <div class="col-sm-10">
                <input type="date" class="form-control text-center" id="expiry_date" v-model="credentials.expiry_date" autocomplete="expiry_date" >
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
            <button type="submit" class="btn btn-primary" @click='Add_product' style="background: linear-gradient(to right, rgba(234, 11, 11, 0.723), rgba(39, 172, 63, 0.5));"> Submit </button>
            </div>
            </div>
        </div>
        <div class="imgcontainer" style="margin: auto;">
            <img src="./static/gif/login3.gif" width="100%" height="50%" alt="Avatar" class="avatar">
        </div>
    </div>
`,

data() {
    return {
        credentials: {
            product_name : null,
            product_image : null,
            manufacture_date : null,
            expiry_date : null,
            rate : null,
            unit : null,
            product_count : null,
        } ,
        error: null,
        token: localStorage.getItem('access_token'),
        id: localStorage.getItem('id')
    }
},

methods: {

    onFileChange(event) {
        const file = event.target.files[0];
        this.credentials.product_image = file;
    },
    async Add_product() {
            
        const category_name = this.$route.params.category_name; 
        console.log(category_name, "lklklklkl")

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


        const res = await fetch(`/api/add_product/${this.id}/${category_name}`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${this.token}`,
                
            }, 
            body: formData,

        })
        console.log("sent to server")
        const data = await res.json();
        console.log("got data", data)
        
        if (res.ok) {
            console.log(data)
            
            this.$router.push({ path: `/Products_of_cat/${this.id}/${category_name}`})
        } 
        else {
        
            this.error = data.message

            
        }

        },
    },

}