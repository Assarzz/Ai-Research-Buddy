<script>
  import Router from 'svelte-spa-router';

  import Home from './routes/home/page.svelte';
  import Login from './routes/login/page.svelte';
  import Signup from './routes/signup/page.svelte';
  import News from './routes/news/page.svelte';
  const routes = {
    '/': Home,
    '/login': Login,
    '/signup': Signup,
    '/news': News,
  };
</script>

<Router {routes} />
