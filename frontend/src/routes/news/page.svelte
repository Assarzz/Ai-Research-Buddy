<script lang="ts">
    import { onMount } from "svelte";


	let { user } = $props();

    onMount(async ()=>{
        const response = await fetch("/api/get_user");
        console.log(response);

        const data = await response.json();
        user = data.user;
        console.log(user);
        if (!user) {
            window.location.href = "/#/login";
            return;
        }
    })

</script>


<p> News</p>