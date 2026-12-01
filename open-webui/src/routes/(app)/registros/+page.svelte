<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { page } from '$app/stores';
	import { env } from '$env/dynamic/public';
	import { showSidebar } from '$lib/stores';

	const SWITCH_URL = (env.PUBLIC_SWITCH_URL || 'http://localhost:8000').replace(/\/$/, '');
	const UNAVAILABLE = 'Não foi possível confirmar sua sessão no chat agora. Tente novamente.';
	const ROLE = {
		admin: 'Administrador',
		gestor: 'Gestor',
		colaborador: 'Colaborador'
	};

	let report: any = null;
	let error = '';
	let month = '';
	let eventType = '';
	let route = '';

	onMount(() => {
		month = $page.url.searchParams.get('month') || '';
		eventType = $page.url.searchParams.get('event_type') || '';
		route = $page.url.searchParams.get('route') || '';
		void load();
	});

	function detailOf(data) {
		return data && typeof data.detail === 'string' ? data.detail : '';
	}

	async function load() {
		const params = new URLSearchParams();
		const requested = month || $page.url.searchParams.get('month') || '';
		const kind = eventType || $page.url.searchParams.get('event_type') || '';
		const chosen = route || $page.url.searchParams.get('route') || '';
		if (requested) params.set('month', requested);
		if (kind) params.set('event_type', kind);
		if (chosen) params.set('route', chosen);
		try {
			const response = await fetch(`${SWITCH_URL}/api/registros?${params}`, {
				credentials: 'include'
			});
			const data = await response.json().catch(() => ({}));
			if (!response.ok) {
				report = null;
				error = detailOf(data) || UNAVAILABLE;
				return;
			}
			report = data;
			error = '';
			month = data.month || requested;
		} catch {
			report = null;
			error = UNAVAILABLE;
		}
	}

	async function applyFilters() {
		const next = new URL($page.url);
		if (month) next.searchParams.set('month', month);
		else next.searchParams.delete('month');
		if (eventType) next.searchParams.set('event_type', eventType);
		else next.searchParams.delete('event_type');
		if (route) next.searchParams.set('route', route);
		else next.searchParams.delete('route');
		next.searchParams.delete('user_email');
		await goto(`${next.pathname}${next.search}`, {
			replaceState: true,
			keepFocus: true,
			noScroll: true
		});
		await load();
	}
</script>

<div
	class="flex flex-col w-full h-full min-w-0 max-w-full overflow-x-hidden overflow-y-auto bg-base-0 dark:bg-base-900 text-base-700 dark:text-base-100 px-6 py-6 {$showSidebar
		? 'md:max-w-[calc(100%-var(--sidebar-width))]'
		: ''}"
>
	{#if error}
		<p id="load-error">{error}</p>
	{:else if report}
		<p id="who">{report.viewer.name} · {ROLE[report.viewer.role]}</p>
		<p class="mt-4 flex flex-wrap gap-3">
			<label for="month">Mês</label>
			<input id="month" type="month" bind:value={month} on:change={applyFilters} />
			<label for="event_type">Tipo</label>
			<select id="event_type" bind:value={eventType} on:change={applyFilters}>
				<option value="">Todos os tipos</option>
				<option value="turn">turno</option>
				<option value="blocked_by_limit">bloqueado por limite</option>
				<option value="access_denied">entrada recusada</option>
				<option value="attachment_rejected">anexo recusado</option>
			</select>
			<label for="route">Rota</label>
			<select id="route" bind:value={route} on:change={applyFilters}>
				<option value="">Todas as rotas</option>
				<option value="numero">número</option>
				<option value="simples">simples</option>
				<option value="forte">forte</option>
			</select>
		</p>
		<section class="mt-6">
			{#if report.events.length}
				<div class="max-w-full overflow-x-auto">
					<table>
						<thead>
							<tr>
								<th>Quando</th>
								<th>Quem</th>
								<th>Setor</th>
								<th>Tipo</th>
								<th>Rota</th>
								<th>Motivo</th>
								<th>Modelo</th>
								<th>Tokens</th>
								{#if report.viewer.role !== 'colaborador'}
									<th>Custo</th>
								{/if}
							</tr>
						</thead>
						<tbody>
							{#each report.events as event (event.id)}
								<tr>
									<td>{event.when}</td>
									<td>{event.name}</td>
									<td>{event.sector}</td>
									<td>{event.event_label}</td>
									<td>{event.route_label}</td>
									<td>{event.route_reason}</td>
									<td>{event.model_id}</td>
									<td>{event.tokens_label}</td>
									{#if report.viewer.role !== 'colaborador'}
										<td>{event.cost_label}</td>
									{/if}
								</tr>
							{/each}
						</tbody>
					</table>
				</div>
			{:else}
				<p>Nenhum registro neste mês.</p>
			{/if}
		</section>
	{/if}
</div>
