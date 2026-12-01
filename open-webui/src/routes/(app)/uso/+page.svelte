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
	let formError = '';
	let month = '';

	onMount(() => {
		month = $page.url.searchParams.get('month') || '';
		void load();
	});

	function routes(turns) {
		return `número ${turns.numero} · simples ${turns.simples} · forte ${turns.forte}`;
	}

	function whole(raw: string) {
		const text = raw.trim();
		if (!/^\d+$/.test(text)) return null;
		return Number(text);
	}

	function detailOf(data) {
		return data && typeof data.detail === 'string' ? data.detail : '';
	}

	async function load() {
		const params = new URLSearchParams();
		const requested = month || $page.url.searchParams.get('month') || '';
		if (requested) params.set('month', requested);
		const machine = $page.url.searchParams.get('machine_monthly_usd');
		if (machine) params.set('machine_monthly_usd', machine);
		try {
			const response = await fetch(`${SWITCH_URL}/api/uso?${params}`, { credentials: 'include' });
			const data = await response.json().catch(() => ({}));
			if (!response.ok) {
				report = null;
				error = detailOf(data) || UNAVAILABLE;
				return;
			}
			report = data;
			error = '';
			formError = '';
			month = data.month;
		} catch {
			report = null;
			error = UNAVAILABLE;
		}
	}

	async function onMonthChange() {
		const next = new URL($page.url);
		if (month) next.searchParams.set('month', month);
		else next.searchParams.delete('month');
		await goto(`${next.pathname}${next.search}`, {
			replaceState: true,
			keepFocus: true,
			noScroll: true
		});
		await load();
	}

	async function send(path: string, body, method: string) {
		formError = '';
		try {
			const response = await fetch(`${SWITCH_URL}${path}`, {
				method,
				credentials: 'include',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify(body)
			});
			const data = await response.json().catch(() => ({}));
			if (!response.ok) {
				formError = detailOf(data) || 'Não deu para salvar.';
				return;
			}
			await load();
		} catch {
			formError = UNAVAILABLE;
		}
	}

	function saveCap(slug: string) {
		const input = document.getElementById(`cap-input-${slug}`) as HTMLInputElement | null;
		const cap = whole(input?.value || '');
		if (cap == null) {
			formError = 'Informe um número inteiro de tokens.';
			return;
		}
		void send(`/api/setores/${encodeURIComponent(slug)}/teto`, { monthly_cap_tokens: cap }, 'PUT');
	}

	function saveSectorBonus(slug: string) {
		const input = document.querySelector(
			`[data-sector-bonus="${slug}"]`
		) as HTMLInputElement | null;
		const tokens = whole(input?.value || '');
		if (tokens == null || tokens <= 0) {
			formError = 'Informe um bônus maior que zero.';
			return;
		}
		void send(
			`/api/setores/${encodeURIComponent(slug)}/bonus`,
			{ tokens, month },
			'POST'
		);
	}

	function saveLimit(email: string) {
		const input = document.querySelector(`[data-limit-for="${email}"]`) as HTMLInputElement | null;
		const raw = (input?.value || '').trim();
		const tokens = raw === '' ? null : whole(raw);
		if (raw !== '' && tokens == null) {
			formError = 'Informe um número inteiro de tokens.';
			return;
		}
		void send(
			`/api/pessoas/${encodeURIComponent(email)}/limite`,
			{ monthly_limit_tokens: tokens },
			'PUT'
		);
	}

	function saveBonus(email: string) {
		const input = document.querySelector(`[data-bonus-for="${email}"]`) as HTMLInputElement | null;
		const tokens = whole(input?.value || '');
		if (tokens == null || tokens <= 0) {
			formError = 'Informe um bônus maior que zero.';
			return;
		}
		void send(`/api/pessoas/${encodeURIComponent(email)}/bonus`, { tokens, month }, 'POST');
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
		<p class="mt-3 max-w-[68ch]">{report.safety}</p>
		<p class="mt-4">
			<label for="month">Mês</label>
			<input id="month" type="month" bind:value={month} on:change={onMonthChange} />
		</p>
		<p class="mt-3 min-h-[1.2em]" id="form-error">{formError}</p>

		{#if report.viewer.role === 'colaborador'}
			<section id="person">
				<p id="own-tokens">{report.person.tokens} tokens no mês</p>
				{#if report.person.notice}
					<p id="limit-notice">{report.person.notice}</p>
				{:else}
					<p id="limit-counter">
						Limite do mês (rota forte): {report.person.spent_strong_tokens} / {report.person
							.effective_limit_tokens} tokens ({report.person.percent}%)
					</p>
				{/if}
				{#if report.person.state}
					<p id="limit-state">{report.person.state}</p>
				{/if}
				{#if report.person.warning}
					<p id="limit-warning">{report.person.warning}</p>
				{/if}
				<p id="own-routes">{routes(report.person.turns)}</p>
			</section>
			<section class="mt-6">
				<h2>Turnos</h2>
				{#if report.events.length}
					<div class="max-w-full overflow-x-auto">
						<table>
							<thead>
								<tr>
									<th>Quando</th><th>Tipo</th><th>Rota</th><th>Motivo</th><th>Modelo</th><th
										>Tokens</th
									>
								</tr>
							</thead>
							<tbody>
								{#each report.events as event (event.id)}
									<tr>
										<td>{event.when}</td>
										<td>{event.event_label}</td>
										<td>{event.route_label}</td>
										<td>{event.route_reason}</td>
										<td>{event.model_id}</td>
										<td>{event.tokens_label}</td>
									</tr>
								{/each}
							</tbody>
						</table>
					</div>
				{:else}
					<p>Nenhum turno neste mês.</p>
				{/if}
			</section>
		{:else}
			{#if report.viewer.role === 'admin' && report.company}
				<section id="company">
					<h2>Empresa</h2>
					<p>
						<span id="company-tokens">{report.company.tokens}</span> tokens
						<span id="company-cost">{report.company.cost_label}</span>
					</p>
					<p id="company-routes">{routes(report.company.turns)}</p>
					<p>A empresa não tem teto.</p>
				</section>
			{/if}
			{#if report.estimated_simples_label}
				<section id="estimated">
					<h2>Economia estimada</h2>
					<p id="estimated-simples">Rota simples: {report.estimated_simples_label}</p>
					<p id="estimated-numero">Rota de número: {report.estimated_numero_label}</p>
					<p id="estimated-gross">Total bruto: {report.estimated_gross_label}</p>
					{#if report.estimated_net_label}
						<p id="estimated-net">Saldo estimado: {report.estimated_net_label}</p>
					{/if}
					<p id="machine">
						{report.machine_notice || `Máquina no mês: ${report.machine_label}`}
					</p>
				</section>
			{/if}
			<section>
				<h2>{report.viewer.role === 'gestor' ? 'Setor' : 'Setores'}</h2>
				{#each report.sectors as sector (sector.slug)}
					<article id="sector-{sector.slug}">
						<h3>{sector.name}</h3>
						<p>{sector.tokens} tokens {sector.cost_label}</p>
						<p>{routes(sector.turns)}</p>
						{#if sector.cap_notice}
							<p id="cap-{sector.slug}">{sector.cap_notice}</p>
						{:else}
							<p id="cap-{sector.slug}">
								Teto {sector.effective_cap_tokens} · distribuído {sector.distributed_tokens} · reserva
								{sector.reserve_tokens}
							</p>
						{/if}
						{#if report.viewer.role === 'admin'}
							<p>
								<label>
									Teto do setor
									<input
										id="cap-input-{sector.slug}"
										type="number"
										min="0"
										step="1"
										value={sector.monthly_cap_tokens ?? ''}
									/>
								</label>
								<button type="button" on:click={() => saveCap(sector.slug)}>Salvar teto</button>
								<label>
									Bônus do mês
									<input data-sector-bonus={sector.slug} type="number" min="1" step="1" />
								</label>
								<button type="button" on:click={() => saveSectorBonus(sector.slug)}
									>Subir teto do mês</button
								>
							</p>
						{/if}
						{#if sector.notice}
							<p>{sector.notice}</p>
						{/if}
						{#if sector.people.length}
							<div class="max-w-full overflow-x-auto">
								<table>
									<thead>
										<tr>
											<th>Pessoa</th><th>Tokens</th><th>Custo</th><th>Número</th><th>Simples</th
											><th>Forte</th><th>Limite</th>
										</tr>
									</thead>
									<tbody>
										{#each sector.people as person (person.email)}
											<tr>
												<td>{person.name} {person.email}</td>
												<td>{person.tokens}</td>
												<td>{person.cost_label}</td>
												<td>{person.turns.numero}</td>
												<td>{person.turns.simples}</td>
												<td>{person.turns.forte}</td>
												<td>
													{person.percent_label}
													{#if report.viewer.role === 'gestor'}
														<input
															data-limit-for={person.email}
															type="number"
															min="0"
															step="1"
															value={person.monthly_limit_tokens ?? ''}
														/>
														<button type="button" on:click={() => saveLimit(person.email)}
															>Salvar limite</button
														>
														<input data-bonus-for={person.email} type="number" min="1" step="1" />
														<button type="button" on:click={() => saveBonus(person.email)}
															>Dar bônus</button
														>
													{/if}
												</td>
											</tr>
										{/each}
									</tbody>
								</table>
							</div>
						{/if}
					</article>
				{/each}
			</section>
			<section>
				<h2>Modelos</h2>
				{#if report.models.length}
					<div class="max-w-full overflow-x-auto">
						<table>
							<thead>
								<tr><th>Modelo</th><th>Tokens</th><th>Custo</th><th>Turnos</th></tr>
							</thead>
							<tbody>
								{#each report.models as model (model.model_id)}
									<tr>
										<td>{model.model_id}</td>
										<td>{model.tokens}</td>
										<td>{model.cost_label}</td>
										<td>{model.turns.numero + model.turns.simples + model.turns.forte}</td>
									</tr>
								{/each}
							</tbody>
						</table>
					</div>
				{:else}
					<p>Nenhum modelo neste mês.</p>
				{/if}
			</section>
			<section>
				<h2>Registros</h2>
				{#if report.events.length}
					<div class="max-w-full overflow-x-auto">
						<table>
							<thead>
								<tr>
									<th>Quando</th><th>Quem</th><th>Setor</th><th>Tipo</th><th>Rota</th><th
										>Motivo</th
									><th>Modelo</th><th>Tokens</th><th>Custo</th>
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
										<td>{event.cost_label}</td>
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
	{/if}
</div>
