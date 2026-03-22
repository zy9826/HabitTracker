import { createApp } from 'vue';
import { createPinia } from 'pinia';
import 'element-plus/es/components/message/style/css';
import 'element-plus/es/components/notification/style/css';
import App from './App.vue';
import { router } from './router';
import { useAppStore } from './stores/app';
import { useAuthStore } from './stores/auth';
import './styles.css';

const app = createApp(App);
const pinia = createPinia();

app.use(pinia);
app.use(router);

const authStore = useAuthStore(pinia);
const appStore = useAppStore(pinia);
authStore.initialize();
appStore.refreshPrivacyStatus();

app.mount('#app');
