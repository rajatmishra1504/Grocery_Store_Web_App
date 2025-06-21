import Home from './components/Home.js'
import Adminhome from './components/Adminhome.js'
import Managerhome from './components/Managerhome.js'
import Userhome from './components/Userhome.js'

import Login from './components/Login.js'
import Approve_managers from './components/Approve_managers.js'
import Sign_up from './components/Sign_up.js'
import Add_category from './components/Add_category.js'
import Approve_category from './components/Approve_category.js'
import Update_category from './components/Update_category.js'
import Products_of_cat from './components/Products_of_cat.js'
import Add_product from './components/Add_product.js'
import Update_product from './components/Update_product.js'
import products_for_user from './components/products_for_user.js'
import All_product from './components/All_product.js'
import All_product_of_particular_manager from './components/All_product_of_particular_manager.js'
import cart from './components/cart.js'
import Denial_reg from './components/Denial_reg.js'
import Cat_update_req from './components/Cat_update_req.js'
import Cat_del_req from './components/Cat_del_req.js'
import Denial_update_cat from './components/Denial_update_cat.js'
import Denial_del_cat from './components/Denial_del_cat.js'
import All_category_for_admin from './components/All_category_for_admin.js'
import Admin_info from './components/Admin_info.js'

const routes = [
    {path: '/', component: Home, name: 'Home'},

    {path: '/Admin_info', component: Admin_info, name: 'Admin_info'},

    {path: '/Adminhome', component: Adminhome, name: 'Adminhome'},
    {path: '/Managerhome', component: Managerhome, name: 'Managerhome'},
    {path: '/Userhome', component: Userhome, name: 'Userhome'},



    {path: '/login', component: Login, name: 'Login'},
    {path: '/Approve_managers', component: Approve_managers},
    {path: '/Sign_up', component: Sign_up, name: 'Sign_up'},
    {path: '/Add_category', component: Add_category, name: 'Add_category'},
    
    {path: '/All_category_for_admin', component: All_category_for_admin, name: 'All_category_for_admin'},


    {path: '/Approve_category', component: Approve_category, name: 'Approve_category'},
    {path: '/Update_category/:id/:category_id', component: Update_category, name: 'Update_category'},
    {path: '/Products_of_cat/:id/:category_name', component: Products_of_cat, name: 'Products_of_cat'},

    {path: '/Add_product/:id/:category_name', component: Add_product, name: 'Add_product'},
    {path: '/Update_product/:id/:category_id/:product_id', component: Update_product, name: 'Update_product'},

    {path: '/products_for_user/:id/:category_name', component: products_for_user, name: 'products_for_user'},
    {path: '/All_product', component: All_product, name: 'All_product'},
    {path: '/All_product_of_particular_manager', component : All_product_of_particular_manager, name: 'All_product_of_particular_manager'},

    {path: '/cart/:id', component: cart, name: 'cart'},

    {path: '/Denial_reg/:c_id', component: Denial_reg, name: 'Denial_reg'},
    {path: '/Cat_update_req', component: Cat_update_req, name: 'Cat_update_req'},
    {path: '/Denial_update_cat/:id', component: Denial_update_cat, name: 'Denial_update_cat'},
    {path: '/Cat_del_req', component: Cat_del_req, name: 'Cat_del_req'},
    {path: '/Denial_del_cat/:category_id', component: Denial_del_cat, name: 'Denial_del_cat'},
]


export default new VueRouter({
    routes,
})