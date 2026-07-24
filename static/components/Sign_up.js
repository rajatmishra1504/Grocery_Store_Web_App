export default {
    template : `


    <div style="display:flex">
    
        <div class="imgcontainer" style="margin: auto;">
            <img src="./static/gif/gif2.gif" width="100%" height="100%" alt="Avatar" class="avatar">
        </div>
        <div  class=' d-flex justify-content-center ' style="border-radius: 16%;font-family: cursive;font-weight: 200; margin:auto; width:40%; background-image: radial-gradient( circle farthest-corner at 10% 20%,  rgba(222,168,248,1) 0%, rgba(168,222,248,1) 21.8%, rgba(189,250,205,1) 35.6%, rgba(243,250,189,1) 52.9%, rgba(250,227,189,1) 66.8%, rgba(248,172,172,1) 90%, rgba(254,211,252,1) 99.7% );">
            <div>

                <div class='text-danger'><h4>{{error}}</h4></div>

                <div class=" mb-4 ">
                    <label for="username" class="col-sm-4 col-form-label">Username</label>
                    <div class="col-sm-10">
                    <input type="username" class="form-control text-center" id="username" v-model="credentials.username" autocomplete="username" >
                    </div>
                </div>    

                <div class=" mb-4 ">
                    <label for="email" class="col-sm-4 col-form-label">Email</label>
                    <div class="col-sm-10">
                    <input type="email" class="form-control text-center" id="email" placeholder="name@example.com" v-model="credentials.email" autocomplete="email">
                    </div>
                </div>

                <div class=" mb-4">
                    <label for="password" class="col-sm-4 col-form-label">Password</label>
                    <div class="col-sm-10">
                    <input type="password" class="form-control text-center" id="password" v-model="credentials.password" autocomplete="current-password">
                    </div>
                </div>

                
                    <div class="col-form-label col-sm-4 pt-0 "> Role </div>
                    <div class="col-sm-10">
                        <div>
                            <input type="radio" name="role" id="admin" value="admin" v-model="credentials.role">
                            <label for="admin"> admin </label>
                        </div>
                        <div>
                            <input  type="radio" name="role" id="manager" value="manager" v-model="credentials.role">
                            <label  for="manager"> manager </label>
                        </div>
                        <div class=" mb-4" >
                            <input  type="radio" name="role" id="normal_user" value="normal_user" v-model="credentials.role" >
                            <label for="normal_user"> normal_user </label>
                        </div>
                    </div>
                
                <div class = "mb-1 text-center" >
                    <button type="submit" class="btn btn-primary" @click='register' style="background: linear-gradient(to right, rgba(234, 11, 11, 0.723), rgba(39, 172, 63, 0.5));"> Register </button>
                </div>
                <div class = "mb-1 text-center" >
                    <span><router-link  :to="'/'"><button style="background: linear-gradient(to right, rgba(504, 511, 151, 0.723), rgba(39, 172, 63, 0.5));"><i> Back </i></button></router-link></span>
                </div>
            
            </div>
        </div>
        <div class="imgcontainer" style="margin: auto;margin-left:0px">
            <img src="./static/gif/login3.gif" width="80%" height="50%" alt="Avatar" class="avatar">
        </div>
    </div>
`,

data() {
    return {
        credentials: {
            username : null,
            email : null,
            password : null,
            role : null,
        } ,
        error: null,
    }
},

    methods: {
        async register() {
             
                const res = await fetch('/api/register', {
                    method: 'POST',
                    headers: {
                        'Content-Type' : 'application/json',
                    }, 
                    body: JSON.stringify(this.credentials),

                })

                const contentType = res.headers.get('content-type') || ''
                const data = contentType.includes('application/json')
                    ? await res.json()
                    : { message: await res.text() }
                 
                if (res.ok) {
                    console.log(data)
                    alert(data.message)
                    this.$router.push({ path: '/'})
                } else {
                    
                    this.error = data.message

                    
                }

        },
    },
}