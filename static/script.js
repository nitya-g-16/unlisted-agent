(() => {

    const $ = id => document.getElementById(id);

    let charts = [];

    const names = {
        get_housing_violations: 'HPD housing violations',
        get_housing_complaints: 'HPD complaints',
        get_hpd_complaints: 'HPD complaints',
        get_building_violations: 'DOB violations',
        get_bedbugs: 'Bedbug filings',
        get_property_complaints: 'Property 311 requests',
        get_neighborhood_complaints: 'Neighborhood 311 requests',
        get_property_characteristics: 'PLUTO',
        get_property_registration: 'HPD registration',
        get_management_contacts: 'Management contacts',
        get_litigation: 'Housing litigation',
        get_property_news: 'News & Public Records'
    };

    const datasetIds = {
        get_housing_violations: 'wvxf-dwi5',
        get_housing_complaints: 'ygpa-z7cr',
        get_hpd_complaints: 'ygpa-z7cr',
        get_building_violations: '3h2n-5cm9',
        get_bedbugs: 'wz6d-d3jb',
        get_property_complaints: 'erm2-nwe9',
        get_neighborhood_complaints: 'erm2-nwe9',
        get_property_characteristics: '64uk-42ks',
        get_property_registration: 'tesw-yqqr',
        get_management_contacts: 'feu5-w2e2',
        get_litigation: '59kj-x8nc'
    };

    const el = (tag, text, cls) => {

        const x = document.createElement(tag);

        if (text != null) {
            x.textContent = text;
        }

        if (cls) {
            x.className = cls;
        }

        return x;
    };

    const fmt = x => {

        if (x == null) return '—';

        if (typeof x === 'number') {
            return x.toLocaleString();
        }

        return String(x).replace(
            /^(\d+)\.0+$/,
            '$1'
        );
    };


    // ==========================================
    // STREET VIEW
    // ==========================================

    function loadPropertyImage(p) {

        const img = $('propertyImage');
        const fallback = $('photoFallback');

        if (!img || !fallback) return;

        img.hidden = true;
        fallback.hidden = false;

        img.removeAttribute('src');

        if (
            p.latitude == null ||
            p.longitude == null
        ) {
            return;
        }

        img.onload = () => {

            img.hidden = false;
            fallback.hidden = true;
        };

        img.onerror = () => {

            img.hidden = true;
            fallback.hidden = false;
        };

        img.src =
            '/api/streetview'
            + `?latitude=${encodeURIComponent(p.latitude)}`
            + `&longitude=${encodeURIComponent(p.longitude)}`;
    }


    // ==========================================
    // DASHBOARD COMPONENTS
    // ==========================================

    function card(title, area) {

        const x = el(
            'article',
            null,
            'panel'
        );

        x.dataset.area = area;
        x.dataset.kind = title;

        x.append(el('h2', title));

        $('dashboard').append(x);

        return x;
    }


    function metrics(parent, items) {

        const row = el(
            'div',
            null,
            'metrics'
        );

        for (const [label, value] of items) {

            const m = el(
                'div',
                null,
                'metric'
            );

            m.append(
                el('strong', fmt(value)),
                el('small', label)
            );

            row.append(m);
        }

        parent.append(row);
    }


    function chart(parent, type, entries) {

        if (!entries.length || !window.Chart) {
            return;
        }

        const wrap = el(
            'div',
            null,
            'chart'
        );

        const canvas = el('canvas');

        wrap.append(canvas);
        parent.append(wrap);

        const instance = new Chart(canvas, {

            type,

            data: {

                labels: entries.map(x => x[0]),

                datasets: [{
                    data: entries.map(x => x[1]),

                    backgroundColor:
                        type === 'doughnut'
                            ? ['#39a866', '#ffc523', '#df3e50']
                            : type === 'line'
                                ? '#d9efdc'
                                : '#39865d',

                    borderColor:
                        type === 'doughnut'
                            ? '#fff'
                            : '#39865d',

                    borderRadius:
                        type === 'bar' ? 4 : 0,

                    fill: type === 'line',

                    tension: 0
                }]
            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                indexAxis:
                    type === 'bar' ? 'y' : 'x',

                plugins: {

                    legend: {

                        display:
                            type === 'doughnut'
                    }
                },

                scales:
                    type === 'doughnut'
                        ? {}
                        : {
                            x: {
                                beginAtZero:
                                    type === 'bar'
                            },

                            y: {
                                beginAtZero: true
                            }
                        }
            }
        });

        charts.push(instance);
    }


    function topCategories(obj, n = 6) {

        return Object.entries(obj || {})
            .sort((a, b) => b[1] - a[1])
            .slice(0, n);
    }


    function months(obj) {

        const keys = Object.keys(obj).sort();

        if (!keys.length) return [];

        const end = new Date(
            keys.at(-1) + '-01T00:00:00Z'
        );

        return Array.from(
            {length: 12},

            (_, i) => {

                const dt = new Date(
                    Date.UTC(
                        end.getUTCFullYear(),
                        end.getUTCMonth() - 11 + i,
                        1
                    )
                );

                const k = dt
                    .toISOString()
                    .slice(0, 7);

                return [
                    k,
                    obj[k] ?? (
                        k >= keys[0] ? 0 : null
                    )
                ];
            }
        );
    }


    // ==========================================
    // SAFE EXTERNAL LINKS
    // ==========================================

    function externalLink(label, url, cls) {

        try {

            const parsed = new URL(url);

            if (
                !['http:', 'https:']
                    .includes(parsed.protocol)
            ) {
                return null;
            }

            const a = el(
                'a',
                label,
                cls
            );

            a.href = parsed.href;
            a.target = '_blank';
            a.rel = 'noopener noreferrer';

            return a;

        } catch {

            return null;
        }
    }


    // ==========================================
    // REPORT MARKDOWN
    // ==========================================

    function markdown(text, newsSources = []) {

        const root = $('report');

        root.replaceChildren();

        const sourceLookup = new Map(
            newsSources.map(
                source => [
                    source.source_id,
                    source
                ]
            )
        );

        let list = null;

        for (
            const line of String(text || '').split('\n')
        ) {

            if (!line.trim()) {

                list = null;
                continue;
            }

            if (/^---+$/.test(line.trim())) {
                continue;
            }

            const heading = line.match(
                /^#{1,6}\s+(.*)/
            );

            const bullet = line.match(
                /^\s*(?:[-*]|\d+\.)\s+(.*)/
            );

            let node;

            if (heading) {

                list = null;

                node = el('h3');

                root.append(node);

            } else if (bullet) {

                if (!list) {

                    list = el('ul');

                    root.append(list);
                }

                node = el('li');

                list.append(node);

            } else {

                list = null;

                node = el('p');

                root.append(node);
            }

            const value = (
                heading ||
                bullet ||
                [null, line]
            )[1];

            const parts = value.split(
                /(\*\*.*?\*\*|`[^`]+`|\[NEWS-\d+\])/g
            );

            for (const part of parts) {

                if (
                    part.startsWith('**') &&
                    part.endsWith('**')
                ) {

                    node.append(
                        el(
                            'strong',
                            part.slice(2, -2)
                        )
                    );

                } else if (
                    part.startsWith('`') &&
                    part.endsWith('`')
                ) {

                    node.append(
                        el(
                            'code',
                            part.slice(1, -1)
                        )
                    );

                } else if (
                    /^\[NEWS-\d+\]$/.test(part)
                ) {

                    const sourceId = part.slice(
                        1,
                        -1
                    );

                    const source = sourceLookup.get(
                        sourceId
                    );

                    const link = source
                        ? externalLink(
                            part,
                            source.url,
                            'report-citation'
                        )
                        : null;

                    node.append(
                        link ||
                        document.createTextNode(part)
                    );

                } else {

                    node.append(
                        document.createTextNode(part)
                    );
                }
            }
        }
    }


    // ==========================================
    // NEWS AND PUBLIC RECORDS
    // ==========================================

    function renderNews(d) {

        const x = card(
            'News & Public Records',
            'News'
        );

        x.classList.add('news-panel');

        if (d.status === 'failed') {

            x.append(el(
                'p',
                'External news research was unavailable. '
                + 'This does not indicate an absence '
                + 'of relevant coverage.'
            ));

            return;
        }

        const findings = d.findings || [];

        const propertyCount = findings.filter(
            f => f.scope === 'property'
        ).length;

        const ownershipCount = findings.filter(
            f => [
                'ownership',
                'management'
            ].includes(f.scope)
        ).length;

        const relatedCount = findings.filter(
            f => f.scope === 'related_property'
        ).length;

        const newsMetrics = [
            [
                'Property-specific findings',
                propertyCount
            ],
            [
                'Ownership & management findings',
                ownershipCount
            ]
        ];

        // Related-property verification is not yet implemented.
        // Display this metric only when the backend supports it.

        if (
            d.related_property_findings != null ||
            relatedCount > 0
        ) {

            newsMetrics.push([
                'Related-property findings',
                relatedCount
            ]);
        }

        metrics(x, newsMetrics);

        if (d.registered_entities) {

            const entities = d.registered_entities;

            const entityBox = el(
                'div',
                null,
                'news-entities'
            );

            entityBox.append(
                el('h3', 'Entities researched')
            );

            if (entities.owner_company) {

                entityBox.append(el(
                    'p',
                    `Registered owner: ${entities.owner_company}`
                ));
            }

            if (entities.head_officer) {

                entityBox.append(el(
                    'p',
                    `Head officer: ${entities.head_officer}`
                ));
            }

            if (entities.management_company) {

                entityBox.append(el(
                    'p',
                    `Management: ${entities.management_company}`
                ));
            }

            x.append(entityBox);
        }

        if (d.ownership_network) {
            const network = d.ownership_network;
            const panel = el('div', null, 'news-entities');
            panel.append(el('h3', 'Related property registration checks'));
            for (const item of network.results || []) {
                panel.append(el('h4', item.address || item.candidate_address));
                panel.append(el('p', item.status === 'matching_registration_names'
                    ? 'Matching registered names: ' + item.matches.map(m => `${m.role}: ${m.name}`).join('; ')
                    : item.status === 'no_exact_match' ? 'No exact registered name match found.' : 'Relationship could not be verified.'));
            }
            if (!(network.results || []).length) panel.append(el('p', 'No additional addresses checked.'));
            for (const note of network.limitations || []) panel.append(el('p', note, 'news-disclaimer'));
            for (const url of network.sources || []) {
                const link = el('a', 'HPD registration evidence');
                link.href = url; link.target = '_blank'; link.rel = 'noopener noreferrer';
                panel.append(link, el('p', ''));
            }
            x.append(panel);
        }

        if (d.summary) {

            x.append(el(
                'p',
                d.summary,
                'news-summary'
            ));
        }

        if (d.status === 'partial') {

            x.append(el(
                'p',
                'Some news searches or checks were incomplete.',
                'news-disclaimer'
            ));
        }

        if (!findings.length) {

            x.append(el(
                'p',
                'No sufficiently supported findings were '
                + 'identified in the retrieved sources. '
                + 'Search coverage is not exhaustive.'
            ));
        }

        const scopes = {

            property: 'Direct property coverage',

            ownership: 'Ownership-related',

            management: 'Management-related',

            related_property: 'Related property'
        };

        const eventTypes = {

            allegation: 'Allegation',

            legal_filing: 'Legal filing',

            settlement: 'Settlement',

            court_outcome: 'Court outcome',

            government_action: 'Government action',

            other: 'Public coverage'
        };

        for (const finding of findings) {

            const item = el(
                'section',
                null,
                'news-item'
            );

            const meta = el(
                'div',
                null,
                'news-meta'
            );

            meta.append(el(
                'span',
                scopes[finding.scope] ||
                    finding.scope,
                'news-tag'
            ));

            meta.append(el(
                'span',
                eventTypes[finding.event_type] ||
                    finding.event_type
            ));

            if (finding.event_date) {

                meta.append(el(
                    'span',
                    finding.event_date
                ));
            }

            item.append(meta);

            item.append(el(
                'h3',
                finding.headline
            ));

            if (finding.matched_entity) {

                item.append(el(
                    'p',
                    `Associated entity: ${finding.matched_entity}`,
                    'news-relevance'
                ));
            }

            item.append(el(
                'p',
                finding.summary
            ));

            if (finding.relevance_explanation) {

                item.append(el(
                    'p',
                    finding.relevance_explanation,
                    'news-relevance'
                ));
            }

            const links = el(
                'div',
                null,
                'news-sources'
            );

            for (const source of finding.sources || []) {

                const label = [
                    source.source_id,
                    source.title || source.domain
                ].filter(Boolean).join(' · ');

                const a = externalLink(
                    label,
                    source.url,
                    'news-source'
                );

                if (a) {

                    a.title = source.title || '';

                    links.append(a);
                }
            }

            item.append(links);

            x.append(item);
        }

        if (d.limitations?.length) {

            const details = el(
                'details',
                null,
                'news-limitations'
            );

            details.append(el(
                'summary',
                'Research limitations'
            ));

            const list = el('ul');

            for (const limitation of d.limitations) {

                list.append(el(
                    'li',
                    limitation
                ));
            }

            details.append(list);

            x.append(details);
        }

        x.append(el(
            'p',
            'Automated summaries. Review original sources. '
            + 'Historical coverage does not establish '
            + 'current building conditions. Shared officers '
            + 'or management do not independently establish '
            + 'common legal ownership.',
            'news-disclaimer'
        ));
    }


    // ==========================================
    // SOURCE LINKS
    // ==========================================

    function renderSources(evidence) {

        const root = $('sourceLinks');

        root.replaceChildren();

        const seen = new Set();

        for (
            const [key, value] of Object.entries(evidence)
        ) {

            if (!value) continue;

            if (key === 'get_property_news') {

                for (const source of value.sources || []) {

                    if (
                        !source.url ||
                        seen.has(source.url)
                    ) {
                        continue;
                    }

                    const a = externalLink(
                        `${source.source_id || 'News'} · `
                        + `${(source.title || source.domain || "Original article").slice(0, 110)} ↗`,
                        source.url,
                        'source'
                    );

                    if (a) {

                        a.title = source.title || '';

                        root.append(a);

                        seen.add(source.url);
                    }
                }

                continue;
            }

            const id =
                value.dataset_id ||
                value.source?.dataset_id ||
                value.metadata?.dataset_id ||
                value.source_metadata?.dataset_id;

            const dataset =
                id || datasetIds[key];

            if (
                !/^[a-z0-9]{4}-[a-z0-9]{4}$/
                    .test(dataset || '')
            ) {
                continue;
            }

            const url =
                `https://data.cityofnewyork.us/d/${dataset}`;

            const a = externalLink(
                `${names[key] || key} ↗`,
                url,
                'source'
            );

            if (a) {

                root.append(a);
            }
        }
    }


    // ==========================================
    // DASHBOARD TABS
    // ==========================================

    function renderTabs(evidence) {

        const tabs = $('tabs');

        tabs.replaceChildren();

        const areas = [
            'Overview',
            'Housing',
            'Neighborhood',
            'Ownership',
            'News'
        ];

        const comprehensive = [
            'get_property_characteristics',
            'get_housing_violations',
            'get_neighborhood_complaints',
            'get_housing_complaints'
        ].every(key => evidence[key]);

        for (const area of areas) {

            const available = Array.from(
                $('dashboard').children
            ).some(
                c => c.dataset.area === area
            );

            if (
                area !== 'Overview' &&
                !available
            ) {
                continue;
            }

            const b = el(
                'button',
                area,
                area === 'Overview'
                    ? 'active'
                    : ''
            );

            b.type = 'button';

            b.onclick = () => {

                $('dashboard').classList.toggle(
                    'filtered',
                    area !== 'Overview' ||
                    !comprehensive
                );

                $('dashboard').classList.toggle('detail-view', area !== 'Overview');
                for (const t of tabs.children) {

                    t.classList.toggle(
                        'active',
                        t === b
                    );
                }

                for (
                    const c of $('dashboard').children
                ) {

                    c.hidden =
                        area !== 'Overview' &&
                        (c.dataset.area !== area || c.dataset.kind === 'Monthly reported problems');
                }

                requestAnimationFrame(() => {

                    charts.forEach(instance => {

                        if (
                            instance.canvas.offsetParent
                            !== null
                        ) {
                            instance.resize();
                        }
                    });
                });
            };

            tabs.append(b);
        }
    }


    // ==========================================
    // MAIN DASHBOARD RENDER
    // ==========================================

    function render(r) {

        if (
            r.status === 'clarification_required' ||
            r.status === 'unsupported' ||
            r.status === 'failed'
        ) {

            notice(
                r.question ||
                'No research evidence was available. '
                + 'Please try again.'
            );

            return;
        }

        const p = r.property || {};

        const e = Object.assign(
            {},
            ...(r.research_results || []).map(
                x => x.evidence || {}
            )
        );

        $('results').hidden = false;

        loadPropertyImage(p);

        $('address').textContent = [
            p.address,
            p.borough
        ].filter(Boolean).join(', ');

        $('location').textContent = [
            p.neighborhood,
            p.zip_code,
            p.residential_status === "mixed_use" && "Mixed-use tax lot",
            p.residential_status === "unknown" && "Residential use unconfirmed",
            p.apartment && `Apartment ${p.apartment}`,
            p.bin && `BIN ${p.bin}`
        ].filter(Boolean).join(' · ');

        $('review').textContent =
            r.critic_approved
                ? 'Automated report review passed'
                : 'Automated report review not passed';

        if (
            r.report_warning ||
            p.residential_status === 'unknown' ||
            r.status === 'partial'
        ) {

            notice(
                [r.report_warning, p.residential_status === 'unknown' ? 'Residential use could not be confirmed from PLUTO.' : '', r.status === 'partial' ? 'Some research sources were unavailable.' : ''].filter(Boolean).join(' ')
            );
        }

        charts.forEach(c => c.destroy());

        charts = [];

        $('dashboard').replaceChildren();

        $('dashboard').classList.toggle(
            'filtered',
            ![
                'get_property_characteristics',
                'get_housing_violations',
                'get_neighborhood_complaints',
                'get_housing_complaints'
            ].every(k => e[k])
        );

        $('dashboard').classList.remove('detail-view');
        let x, d;


        // PROPERTY OVERVIEW

        if (e.get_property_characteristics) {

            d = e.get_property_characteristics
                .records?.[0] || {};

            x = card(
                'Property overview',
                'Ownership'
            );

            metrics(x, [

                ['Building class', d.bldgclass],

                ['Total units', d.unitsres],

                ['Stories', d.numfloors],

                ['Year built', d.yearbuilt],

                ['HPD registration ID', p.registration_id],

                [
                    'Registration expires',
                    e.get_property_registration
                        ?.records?.[0]
                        ?.registrationenddate
                        ?.slice(0, 10)
                ]
            ]);
        }


        // HPD HOUSING VIOLATIONS

        if (e.get_housing_violations) {

            d = e.get_housing_violations;

            x = card(
                'HPD housing violations',
                'Housing'
            );

            const a = d.all_by_class || {};
            const o = d.open_by_class || {};

            const historical = Object.values(a)
                .reduce((s, v) => s + Number(v), 0);

            const open = Object.values(o)
                .reduce((s, v) => s + Number(v), 0);

            metrics(x, [

                [
                    'Historical violations',
                    d.total_violations ?? historical
                ],

                [
                    'Open violations',
                    d.open_violations ?? open
                ],

                [
                    'Closed violations',
                    d.closed_violations
                ]
            ]);

            chart(
                x,
                'doughnut',
                ['A', 'B', 'C']
                    .filter(k => k in a)
                    .map(k => [
                        `Class ${k}`,
                        a[k]
                    ])
            );

            x.append(el(
                'p',
                'Historical violations by class: '
                + 'A — non-hazardous, '
                + 'B — hazardous, '
                + 'C — immediately hazardous.'
            ));

            if (d.apartment_findings) {

                x.append(el(
                    'p',
                    `Apartment ${d.apartment_findings.apartment}: `
                    + `${fmt(d.apartment_findings.open_violations)} `
                    + 'open violations'
                ));
            }
        }


        // HPD COMPLAINTS

        if (
            e.get_hpd_complaints ||
            e.get_housing_complaints
        ) {

            d =
                e.get_housing_complaints ||
                e.get_hpd_complaints;

            x = card(
                'Housing complaints',
                'Housing'
            );

            metrics(x, [

                [
                    'Reported problems',
                    d.total_reported_problems
                ],

                [
                    'Unique complaints',
                    d.unique_complaints
                ]
            ]);

            chart(
                x,
                'bar',
                topCategories(d.problem_categories)
            );

            x.append(el(
                'p',
                'Complaints are reported concerns, '
                + 'not necessarily verified violations.'
            ));

            x = card(
                'Monthly reported problems',
                'Housing'
            );

            chart(
                x,
                'line',
                months(
                    d.monthly_reported_problems || {}
                )
            );
        }


        // NEIGHBORHOOD 311

        if (e.get_neighborhood_complaints) {

            d = e.get_neighborhood_complaints;

            x = card(
                'Neighborhood 311 requests',
                'Neighborhood'
            );

            x.append(el(
                'p',
                `${d.radius_meters} meters · `
                + `Past ${d.lookback_days} days`
            ));

            metrics(x, [

                [
                    'Total requests',
                    d.total_requests
                ],

                [
                    'Noise requests',
                    d.noise_requests
                ],

                [
                    'Noise requests submitted at night',
                    d.nighttime_noise_requests
                ]
            ]);

            chart(
                x,
                'bar',
                topCategories(d.categories)
            );

            x.append(el(
                'p',
                'Requests are reports, not confirmed incidents. '
                + 'Submission time may differ from incident time.'
            ));
        }


        // PROPERTY 311

        if (e.get_property_complaints) {

            d = e.get_property_complaints;

            x = card(
                'Property 311 requests',
                'Neighborhood'
            );

            metrics(x, [

                [
                    'Total requests',
                    d.total_requests
                ]
            ]);

            chart(
                x,
                'bar',
                topCategories(d.categories)
            );

            x.append(el(
                'p',
                'Exact-address matches only; '
                + 'coverage may be incomplete.'
            ));
        }


        // BEDBUG HISTORY

        if (e.get_bedbugs) {

            d = e.get_bedbugs.latest_filing || {};

            x = card(
                'Bedbug history',
                'Housing'
            );

            metrics(x, [

                [
                    'Reported infested units',
                    d.infested_units
                ],

                [
                    'Reported eradicated',
                    d.eradicated_units
                ],

                [
                    'Reported reinfested',
                    d.reinfested_units
                ]
            ]);

            x.append(el(
                'p',
                'Owner-reported · '
                + `${d.period_start?.slice(0, 10) || '—'}`
                + ' to '
                + `${d.period_end?.slice(0, 10) || '—'}`
            ));
        }


        // DOB VIOLATIONS

        if (e.get_building_violations) {

            d = e.get_building_violations;

            x = card(
                'DOB violations',
                'Housing'
            );

            metrics(x, [

                [
                    'Retrieved violations',
                    d.total_violations
                ]
            ]);

            x.append(el(
                'p',
                'Administrative violations do not '
                + 'necessarily establish current '
                + 'physical building conditions.'
            ));
        }


        // HOUSING LITIGATION

        if (e.get_litigation) {

            d = e.get_litigation;

            x = card(
                'Housing litigation',
                'Ownership'
            );

            metrics(x, [

                [
                    'Retrieved cases',
                    d.total_cases
                ]
            ]);

            chart(
                x,
                'bar',
                topCategories(d.case_types)
            );

            x.append(el(
                'p',
                'Case filings do not establish liability.'
            ));
        }


        // REGISTERED OWNERSHIP

        if (e.get_management_contacts) {

            x = card(
                'Registered ownership and management',
                'Ownership'
            );

            for (
                const c of
                e.get_management_contacts.records || []
            ) {

                const name = [
                    c.corporationname,
                    c.firstname,
                    c.lastname
                ].filter(Boolean).join(' ');

                if (!name) continue;

                const role = (
                    c.type ||
                    'Registered contact'
                ).replace(
                    /([a-z])([A-Z])/g,
                    '$1 $2'
                );

                x.append(el(
                    'p',
                    `${role}: ${name}`
                ));
            }
        }


        // NEWS AND PUBLIC RECORDS

        if (e.get_property_news) {

            renderNews(e.get_property_news);
        }


        // Evidence-led descriptions for the selected research tabs.
        const panelFor = kind => Array.from($('dashboard').children)
            .find(c => c.dataset.kind === kind);
        function detail(kind, title, lines) {
            const panel = panelFor(kind);
            if (!panel || !lines.length) return;
            const block = el('div', null, 'detail-evidence');
            block.append(el('h3', title));
            const list = el('ul');
            for (const line of lines) list.append(el('li', line));
            block.append(list);
            panel.append(block);
        }
        const hpd = e.get_housing_violations;
        if (hpd) {
            detail('HPD housing violations', 'Open violations by severity',
                ['A', 'B', 'C'].map(k => `Class ${k}: ${fmt(hpd.open_by_class?.[k] ?? 0)}`));
            const apt = hpd.apartment_findings;
            const records = apt ? (apt.records || []).filter(v => String(v.violationstatus).toUpperCase() === 'OPEN') : (hpd.recent_open_violations || []);
            detail('HPD housing violations', apt ? `Open records for apartment ${apt.apartment}` : 'Selected recent open violations',
                records.slice(0, 6).map(v => [v.apartment && `Apartment ${v.apartment}`, v.class && `Class ${v.class}`, v.description || v.novdescription, (v.violation_id || v.violationid) && `Record ${v.violation_id || v.violationid}`].filter(Boolean).join(' · ')));
        }
        for (const [kind, data, categories] of [
            ['Housing complaints', e.get_housing_complaints || e.get_hpd_complaints, 'problem_categories'],
            ['Neighborhood 311 requests', e.get_neighborhood_complaints, 'categories'],
            ['Property 311 requests', e.get_property_complaints, 'categories']
        ]) {
            if (data) detail(kind, 'Most reported categories', topCategories(data[categories], 5).map(([name, count]) => `${name}: ${fmt(count)}`));
        }
        const near = e.get_neighborhood_complaints;
        if (near && near.total_requests > 0 && near.noise_requests != null) {
            detail('Neighborhood 311 requests', 'Noise context', [
                `${(100 * near.noise_requests / near.total_requests).toFixed(1)}% of retrieved requests concern noise.`,
                'Nighttime counts reflect submission time, not necessarily incident time. Counts do not establish relative noise levels or safety.'
            ]);
        }
        if (e.get_bedbugs) detail('Bedbug history', 'What this means', ['These filings describe building-wide, owner-reported conditions. They do not establish whether a particular apartment currently has bedbugs.']);
        if (e.get_management_contacts) detail('Registered ownership and management', 'Registration context', ['These are roles recorded in the retrieved HPD registration, not independent proof of beneficial ownership.']);

        // DASHBOARD TABS

        renderTabs(e);
        const selectedAreas = r.plan?.research_areas || [];
        if (selectedAreas.length === 1) {
            const target = selectedAreas[0];
            const tab = Array.from($('tabs').children).find(b => b.textContent.toLowerCase() === target);
            if (tab) tab.click();
        }


        // GENERATED REPORT

        markdown(
            r.report,
            e.get_property_news?.sources || []
        );


        // Put the direct answer first for targeted questions.
        const reportPanel = $('report').closest('.report');
        const resultGrid = document.querySelector('.result-grid');
        if (reportPanel && resultGrid) {
            if (selectedAreas.length === 1) resultGrid.before(reportPanel);
            else resultGrid.after(reportPanel);
        }

        // SOURCE LINKS

        renderSources(e);


        // CRITIC REVIEW

        $('reviewDetails').textContent =
            `${r.critic_reviews?.length ?? 0} `
            + 'automated review(s) · '
            + `${r.revision_count ?? 0} revision(s). `
            + 'Report review is not a guarantee of accuracy.';


        // RESEARCH ACTIVITY

        $('activityDetails').open = false;

        $('activityStatus').textContent =
            ' · '
            + (
                r.total_elapsed_seconds ??
                r.elapsed_seconds ??
                '—'
            )
            + 's';

        $('results').scrollIntoView({
            behavior: 'smooth'
        });
    }


    // ==========================================
    // NOTICES
    // ==========================================

    function notice(message) {

        $('notice').hidden = false;

        $('notice').textContent = message;
    }


    // ==========================================
    // EXAMPLE QUESTIONS
    // ==========================================

    for (
        const b of
        document.querySelectorAll('[data-question]')
    ) {

        b.onclick = () => {

            $('question').value =
                b.dataset.question;

            $('question').focus();
        };
    }


    // ==========================================
    // LIVE INVESTIGATION STREAM
    // ==========================================

    $('search').onsubmit = async function(event) {

        event.preventDefault();

        const question = $('question').value.trim();

        if (!question) {

            notice(
                'Enter a NYC property address or question.'
            );

            return;
        }

        $('submit').disabled = true;

        $('submit').textContent =
            'Investigating…';

        $('results').hidden = true;

        $('notice').hidden = true;

        $('progress').hidden = false;

        $('events').replaceChildren();

        $('activityDetails').open = true;

        $('activityStatus').textContent =
            ' · Running';

        let finished = false;

        try {

            const response = await fetch(
                '/api/investigate',
                {
                    method: 'POST',

                    headers: {
                        'Content-Type': 'application/json'
                    },

                    body: JSON.stringify({
                        question
                    })
                }
            );

            if (!response.ok) {

                throw new Error(
                    `Request failed: ${response.status}`
                );
            }

            if (!response.body) {

                throw new Error(
                    'Response stream unavailable.'
                );
            }

            const reader = response.body.getReader();

            const decoder = new TextDecoder();

            let buffer = '';

            while (true) {

                const {
                    done,
                    value
                } = await reader.read();

                if (done) break;

                buffer += decoder.decode(
                    value,
                    {stream: true}
                );

                let split;

                while (
                    (split = buffer.indexOf('\n\n')) >= 0
                ) {

                    const frame = buffer.slice(
                        0,
                        split
                    );

                    buffer = buffer.slice(
                        split + 2
                    );

                    const kind = frame.match(
                        /^event: (.*)$/m
                    )?.[1];

                    const data = frame.match(
                        /^data: (.*)$/m
                    )?.[1];

                    if (!data) continue;

                    const payload = JSON.parse(data);

                    if (kind === 'progress') {

                        const row = el(
                            'div',
                            null,
                            'event'
                        );

                        row.append(

                            el(
                                'span',
                                `${payload.elapsed_seconds ?? ''}s`
                                + ` · ${payload.stage}`
                            ),

                            document.createTextNode(
                                payload.message
                            )
                        );

                        $('events').append(row);

                    } else if (kind === 'result') {

                        render(payload);

                        finished = true;

                        if (
                            payload.status ===
                            'clarification_required'
                        ) {

                            $('activityStatus').textContent =
                                ' · Clarification required';

                        } else if (payload.status === 'unsupported') {

                            $('activityStatus').textContent =
                                ' · Outside research scope';

                        } else if (
                            payload.status === 'failed'
                        ) {

                            $('activityStatus').textContent =
                                ' · Failed';
                        }

                    } else if (kind === 'error') {

                        finished = true;

                        $('activityStatus').textContent =
                            ' · Failed';

                        notice(
                            payload.message ||
                            'Investigation failed.'
                        );
                    }
                }
            }

            if (!finished) {

                $('activityStatus').textContent =
                    ' · Interrupted';

                notice(
                    'Connection ended before the report '
                    + 'was received. Please retry.'
                );
            }

        } catch (error) {

            console.error(
                'Investigation error:',
                error
            );

            $('activityStatus').textContent =
                ' · Failed';

            notice(
                'Unable to complete the investigation. '
                + 'Please retry.'
            );

        } finally {

            $('submit').disabled = false;

            $('submit').textContent =
                'Investigate →';
        }
    };


    // ==========================================
    // NEW SEARCH
    // ==========================================

    $('newSearch').onclick = () => {

        $('question').focus();

        $('question').select();

        $('investigate').scrollIntoView({
            behavior: 'smooth'
        });
    };


    console.log('Unlisted JavaScript loaded');

})();