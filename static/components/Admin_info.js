
export default {
    template : `
    
    <div style="margin: 0rem!important; background-image: radial-gradient( circle farthest-corner at 10% 20%,  rgba(222,168,248,1) 0%, rgba(168,222,248,1) 21.8%, rgba(189,250,205,1) 35.6%, rgba(243,250,189,1) 52.9%, rgba(250,227,189,1) 66.8%, rgba(248,172,172,1) 90%, rgba(254,211,252,1) 99.7% );">


                <div style="display: flex;">

                    <div style="text-align:center;margin:auto">
                        <h1> Admin Profile </h1><br><br><br><br><br>
        
                        <p style="text-align:center;margin:auto"><b><h3>Name :  {{admin.name}}</h3></b></p><br>
                        <p style="text-align:center;margin-right: auto"><b><h3> Email : {{admin.email}}</h3></b></p>
                    </div>
                    <div class="imgcontainer" style="margin-right: auto; margin-left: 0%;width:30%%">
                    <img src="./static/gif/admin.gif" width="100%" height="100%" alt="Avatar" class="avatar">
                    </div>
                </div>

                    

                
            


                    





                <footer  style="display: flex;" class="footer mt-auto py-3 ">
                    <div class="imgcontainer" style="margin: auto;">
                        <img src="./static/gif/gif8.gif" width="100%" height="50%" alt="Avatar" class="avatar">
                    </div>
                    <div class="imgcontainer" style="margin: auto;">
                        <img src="./static/gif/gif6.gif" width="100%" height="50%" alt="Avatar" class="avatar">
                    </div>

                        <div class="imgcontainer" style="margin: auto;">
                            <img src="./static/gif/gif2.gif" width="100%" height="50%" alt="Avatar" class="avatar">
                        </div>
                </footer>
                <div class="container text-center mt-auto ">
                    <span class="text-muted font-italic font-weight-bold">
                        <b><i>Contact us: Email: rajat123@gmail.com | Phone: (123) 456-7890</i></b>
                    </span>
                </div>

        
        </div>`,
  
    data() {
        return {
            userRole: localStorage.getItem('role'),
            token: localStorage.getItem('access_token'),
            admin: {} 
        }
    },
    async mounted(){
        try{
            const res = await fetch('/api/admin_info', {
                method: 'GET',
                headers: {
                    'Authorization': `Bearer ${this.token}`,
                },
            });
            const data = await res.json().catch((e) => {});
            if (res.ok) {
                
                console.log(data);
                this.admin = data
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



    


