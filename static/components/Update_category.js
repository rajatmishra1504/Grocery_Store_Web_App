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
                <label for="category_name" class="col-sm-4 col-form-label">category_name</label>
                <div class="col-sm-10">
                <select v-model="credentials.category_name" class="form-control">
                    <option disabled value="">Select a category</option>
                    <option v-for="category in categoryOptions" :key="category" :value="category">{{ category }}</option>
                </select>
            </div>
            </div>    

            <div class=" mb-4 ">
                <label for="category_description" class="col-sm-4 col-form-label">category_description</label>
                <div class="col-sm-10">
                <input type="category_description" class="form-control text-center" id="category_description" v-model="credentials.category_description" autocomplete="category_description" >
                </div>
            </div>   

            <div class=" mb-4 ">
                <label for="category_image" class="col-sm-4 col-form-label">category_image</label>
                <div class="col-sm-10">
                <input type=file accept="image/*" class="form-control text-center" id="category_image" @change="onFileChange" autocomplete="category_image" >
                </div>
            </div>   
            <div class=" mb-4 ">
                <label for="category_tags" class="col-sm-4 col-form-label">category_tags </label>
                <div class="col-sm-10">
                <input type="category_tags" class="form-control text-center" id="category_tags" v-model="credentials.category_tags" autocomplete="category_tags" >
                </div>
            </div>  
                    
            <div class = "mb-1 text-center" >
            <button type="submit" class="btn btn-primary" @click='updateCategory()' style="background: linear-gradient(to right, rgba(234, 11, 11, 0.723), rgba(39, 172, 63, 0.5));"> Ask Admin for Approval </button>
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
                category_name : null,
                category_description : null,
                category_image : null,
                category_tags : null,
            } ,
            error: null,
            token: localStorage.getItem('access_token'),
            id: localStorage.getItem('id'),
            categoryOptions: ['Baby Care', 'Baking Ingredients', 'Beverages', 'Bread and Bakery', 'Breakfast Foods','Canned Goods', 'Cereal and Granola', 'Cheese and Dairy', 'Cleaning Supplies', 'Coffee and Tea','Condiments and Sauces', 'Confectionery', 'Cooking Oils and Sprays', 'Deli and Prepared Foods','Eggs and Egg Substitutes', 'Ethnic Foods', 'Fish and Seafood', 'Flour and Baking Mixes','Frozen Desserts', 'Frozen Foods', 'Fruits', 'Grains, Rice, and Pasta', 'Herbs and Spices',
            'Household Essentials', 'Ice Cream and Sorbet', 'Juice and Drink Mixes', 'Meat', 'Nuts_and_Seeds','Organic Foods', 'Paper Products', 'Pasta and Noodles', 'Personal Care', 'Pet Food and Supplies','Pickles and Olives', 'Prepared Meals', 'Produce', 'Salad Dressings', 'Snacks', 'Soup and Broth','Spreads and Jams', 'Sugar and Sweeteners', 'Tofu and Meat Alternatives', 'Vegetables', 'Vinegar','Vitamins and Supplements', 'Water and Seltzer', 'Wine and Beer', 'Yogurt and Cultured Dairy','Ziploc Bags and Containers', 'Special Dietary Needs (Gluten-Free, Vegan, etc.)'],
        }
    },

    methods: {
        onFileChange(event) {
            const file = event.target.files[0];
            this.credentials.category_image = file;
        },
        async updateCategory() {
            try {
                
                const id = this.id; // Fetch 'id' from localStorage or pass it as a prop
                const category_id = this.$route.params.category_id; // Fetch 'category_id' from the route
                console.log(category_id)

                const formData = new FormData(); // Create a FormData object

                // Append category details to FormData
                formData.append('category_name', this.credentials.category_name);
                formData.append('category_description', this.credentials.category_description);
                formData.append('category_tags', this.credentials.category_tags);
            
                // Append the image file to FormData if selected
                if (this.credentials.category_image) {
                    console.log("Ddddd",this.credentials.category_image)
                    formData.append('category_image', this.credentials.category_image);
                }
                console.log(formData)
                const res = await fetch(`/request_update_categories/${category_id}`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${this.token}`,
                },
                body: formData,
                });
                const data = await res.text();
                console.log(res, "kkkkkkkkkkkkkk")
                if (!res.ok) {  
                console.error('ffffffffffServer error:', data); 
                this.error = data.message           
                return;
                }
                console.log("mhhhhhhhhhheeeeeoowwww")
                
                alert("Request Sent for admin approval. In case of denial of request, you will be notified through email.")
                console.log('uppo', data);
                
                this.$router.push({ path: '/'})
                this.$router.go(0)
                
    
            } catch (error) {
                
                console.error('Network error:', error, "meowwww");
    
                // Handle network error (show an alert, update UI, etc.)
            }
            },
          
        },
        async mounted() { 
            try{   
            const category__id = this.$route.params.category_id; 
            console.log(category__id)
            console.log("111111111")
            const res = await fetch(`/api/category_details/${category__id}`, {
                method: 'GET',
            });
            console.log("applr")
            const data = await res.json().catch((e) => {});
            console.log(data, "NMNMNMN")
            if (res.ok) {
                console.log(res,"ggggggg")
                const d = Object.values(data);
                console.log(d[0].category_name)
                this.credentials.category_name = d[0].category_name || this.credentials.category_name;
                
                this.credentials.category_description = d[0].category_description || this.credentials.category_description;
                this.credentials.category_tags = d[0].category_tags || this.credentials.category_tags;
                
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