'use strict';

const pageMode = document.body?.dataset?.page || 'community';
const catalogPath = document.body?.dataset?.catalog || '/data/community.json';
const managedLabel = document.body?.dataset?.managedLabel || 'Hermes-managed';

const categoryColors = {
  apple: '#4AA3FF',
  development: '#63D2FF',
  productivity: '#34D399',
  communication: '#F59E0B',
  media: '#F472B6',
  system: '#9CA3AF',
  database: '#A78BFA',
  cloud: '#FB7185',
  security: '#F97316',
  automation: '#22C55E',
  monitoring: '#38BDF8',
  ai: '#C084FC',
  web: '#818CF8',
  mobile: '#FB7185',
  finance: '#86EFAC',
  analytics: '#60A5FA',
  design: '#FBBF24',
  education: '#5EEAD4',
  devops: '#67E8F9',
  note_taking: '#A3E635',
  'note-taking': '#A3E635',
  social_media: '#F9A8D4',
  'social-media': '#F9A8D4',
  research: '#38BDF8',
  gaming: '#FDBA74',
  github: '#7DD3FC'
};

const tierOrder = {
  official: 0,
  proven: 1,
  'secure-reviewed': 2,
  community: 3,
  '': 4
};

const tierMeta = {
  official: { label: 'Official', className: 'badge badge--official' },
  proven: { label: 'Proven', className: 'badge badge--proven' },
  'secure-reviewed': { label: 'Secure', className: 'badge badge--secure' },
  community: { label: 'Community', className: 'badge badge--community' }
};

const state = {
  skills: [],
  filteredSkills: [],
  search: '',
  category: 'All',
  featured: new Set(),
  categories: []
};

function cleanString(value) {
  if (typeof value !== 'string') return '';
  return value.replace(/<[^>]*>/g, '').trim();
}

function escapeCommand(value) {
  return cleanString(String(value));
}

function createEl(tag, options = {}, children = []) {
  const el = document.createElement(tag);

  if (options.className) el.className = options.className;
  if (options.text !== undefined) el.textContent = options.text;
  if (options.title) el.title = options.title;
  if (options.type) el.type = options.type;
  if (options.value) el.value = options.value;
  if (options.href) el.href = options.href;
  if (options.target) el.target = options.target;
  if (options.rel) el.rel = options.rel;
  if (options.role) el.setAttribute('role', options.role);

  if (options.attrs) {
    for (const [key, value] of Object.entries(options.attrs)) {
      if (value !== undefined && value !== null) {
        el.setAttribute(key, String(value));
      }
    }
  }

  if (options.dataset) {
    for (const [key, value] of Object.entries(options.dataset)) {
      if (value !== undefined && value !== null) {
        el.dataset[key] = String(value);
      }
    }
  }

  for (const child of children) {
    if (child === null || child === undefined) continue;
    if (Array.isArray(child)) {
      for (const nested of child) {
        if (nested !== null && nested !== undefined) el.appendChild(nested);
      }
      continue;
    }
    el.appendChild(child);
  }

  return el;
}

function createBadge(label, className, title) {
  return createEl('span', {
    className,
    text: label,
    title
  });
}

function createCategoryBadge(category) {
  const normalized = cleanString(category || 'general') || 'general';
  const color = categoryColors[normalized] || categoryColors[normalized.toLowerCase()] || '#64748B';
  const badge = createEl('span', {
    className: 'category-pill',
    text: normalized.replace(/_/g, '-').replace(/\b\w/g, (m) => m.toUpperCase())
  });
  badge.style.setProperty('--pill-color', color);
  return badge;
}

function commandText(kind, skill) {
  const name = cleanString(skill.name);
  if (pageMode === 'community') {
    if (kind === 'install') {
      return `hermes skills install https://raw.githubusercontent.com/Yasuui/hermes-community-skills/main/skills/community/${encodeURIComponent(name)}/SKILL.md`;
    }
    if (kind === 'remove') {
      return `hermes skills uninstall ${name}`;
    }
    return `rm -rf ~/.hermes/profiles/<profile>/skills/community/${name}`;
  }

  if (kind === 'use') {
    return `/skill ${name}`;
  }
  return `hermes skills inspect ${name}`;
}

async function copyText(text) {
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text);
      showToast('Copied to clipboard');
      return true;
    }
  } catch (error) {
    console.warn('Clipboard API copy failed, falling back', error);
  }

  try {
    const fallback = document.createElement('textarea');
    fallback.value = text;
    fallback.setAttribute('readonly', '');
    fallback.style.position = 'fixed';
    fallback.style.opacity = '0';
    fallback.style.pointerEvents = 'none';
    document.body.appendChild(fallback);
    fallback.select();
    const ok = document.execCommand('copy');
    document.body.removeChild(fallback);
    if (ok) {
      showToast('Copied to clipboard');
      return true;
    }
  } catch (fallbackError) {
    console.error('Clipboard copy failed', fallbackError);
  }

  showToast('Copy failed', 'error');
  return false;
}

let toastTimer = null;
function showToast(message, type = 'success') {
  const toast = document.getElementById('toast');
  if (!toast) return;

  if (toastTimer) clearTimeout(toastTimer);
  toast.textContent = message;
  toast.dataset.type = type;
  toast.hidden = false;
  toast.classList.add('toast--show');

  toastTimer = setTimeout(() => {
    toast.classList.remove('toast--show');
    setTimeout(() => {
      toast.hidden = true;
    }, 180);
  }, 2200);
}

function validateSkill(skill) {
  if (!skill || typeof skill !== 'object') return false;

  const baseRequired = pageMode === 'community'
    ? ['name', 'category', 'description', 'author']
    : ['name', 'category', 'description', 'tier'];

  for (const field of baseRequired) {
    if (typeof skill[field] !== 'string' || cleanString(skill[field]) === '') {
      console.warn(`Rejected skill ${skill.name || '?'}: missing ${field}`);
      return false;
    }
  }

  if (skill.tags !== undefined && !Array.isArray(skill.tags)) {
    console.warn(`Rejected skill ${skill.name || '?'}: tags must be an array`);
    return false;
  }

  if (pageMode === 'managed' && skill.tier && !(skill.tier in tierMeta)) {
    console.warn(`Rejected skill ${skill.name || '?'}: invalid tier ${skill.tier}`);
    return false;
  }

  return true;
}

function normalizeSkill(skill) {
  return {
    name: cleanString(skill.name),
    category: cleanString(skill.category),
    description: cleanString(skill.description),
    author: cleanString(skill.author || ''),
    tier: cleanString(skill.tier || ''),
    tags: Array.isArray(skill.tags) ? skill.tags.map((tag) => cleanString(String(tag))).filter(Boolean) : [],
    tested: cleanString(skill.tested || ''),
    tested_note: cleanString(skill.tested_note || skill.testedNote || ''),
    featured: false
  };
}

async function loadCatalog() {
  const loadingState = document.getElementById('resultText');
  const emptyState = document.getElementById('emptyState');

  try {
    if (loadingState) loadingState.textContent = 'Loading catalog…';
    if (emptyState) emptyState.hidden = true;

    const response = await fetch(catalogPath, { cache: 'no-store' });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }

    const data = await response.json();
    const skillContainer = data && typeof data.skills === 'object' && !Array.isArray(data.skills) ? data.skills : null;
    const rawSkills = Array.isArray(data.skills)
      ? data.skills
      : Array.isArray(skillContainer?.community)
        ? skillContainer.community
        : Array.isArray(data.community)
          ? data.community
          : [];
    state.featured = new Set(
      Array.isArray(skillContainer?.featured)
        ? skillContainer.featured
        : Array.isArray(data.featured)
          ? data.featured
          : []
    );

    const normalized = [];
    let rejected = 0;

    for (const skill of rawSkills) {
      if (!validateSkill(skill)) {
        rejected += 1;
        continue;
      }
      const item = normalizeSkill(skill);
      item.featured = state.featured.has(item.name);
      normalized.push(item);
    }

    if (rejected > 0) {
      console.warn(`Rejected ${rejected} malformed skill record(s)`);
    }

    state.skills = sortSkills(normalized);
    state.filteredSkills = [...state.skills];
    state.categories = [...new Set(state.skills.map((skill) => skill.category).filter(Boolean))].sort((a, b) => a.localeCompare(b));

    return {
      skills: state.skills,
      categories: state.categories
    };
  } catch (error) {
    console.error('Catalog load failed', error);
    if (loadingState) loadingState.textContent = 'Failed to load catalog';
    if (emptyState) {
      emptyState.hidden = false;
      emptyState.textContent = 'Unable to load the catalog right now.';
    }
    return { skills: [], categories: [] };
  }
}

function sortSkills(skills) {
  return [...skills].sort((left, right) => {
    if (left.featured !== right.featured) {
      return left.featured ? -1 : 1;
    }

    if (pageMode === 'managed') {
      const leftRank = tierOrder[left.tier] ?? 9;
      const rightRank = tierOrder[right.tier] ?? 9;
      if (leftRank !== rightRank) return leftRank - rightRank;
    }

    return left.name.localeCompare(right.name);
  });
}

function updateStats() {
  const totalValue = document.getElementById('statTotalValue');
  const categoryValue = document.getElementById('statCategoryValue');
  const extraValue = document.getElementById('statExtraValue');
  const extraLabel = document.getElementById('statExtraLabel');

  const total = state.skills.length;
  const categories = state.categories.length;

  if (totalValue) totalValue.textContent = String(total);
  if (categoryValue) categoryValue.textContent = String(categories);

  if (pageMode === 'community') {
    const tested = state.skills.filter((skill) => skill.tested).length;
    if (extraValue) extraValue.textContent = String(tested);
    if (extraLabel) extraLabel.textContent = 'Tested';
  } else {
    const official = state.skills.filter((skill) => skill.tier === 'official').length;
    if (extraValue) extraValue.textContent = String(official);
    if (extraLabel) extraLabel.textContent = 'Official';
  }
}

function renderCategoryFilters() {
  const container = document.getElementById('categoryFilters');
  if (!container) return;

  container.innerHTML = '';

  const allButton = createEl('button', {
    className: `chip${state.category === 'All' ? ' chip--active' : ''}`,
    text: 'All',
    type: 'button',
    dataset: { category: 'All' },
    attrs: { role: 'tab' }
  }, [createEl('span', { className: 'chip__count', text: ` ${state.skills.length}` })]);

  container.appendChild(allButton);

  const counts = new Map();
  for (const skill of state.skills) {
    counts.set(skill.category, (counts.get(skill.category) || 0) + 1);
  }

  for (const category of state.categories) {
    const button = createEl('button', {
      className: `chip${state.category === category ? ' chip--active' : ''}`,
      text: category.replace(/_/g, '-').replace(/\b\w/g, (m) => m.toUpperCase()),
      type: 'button',
      dataset: { category },
      attrs: { role: 'tab' }
    }, [createEl('span', { className: 'chip__count', text: ` ${counts.get(category) || 0}` })]);

    const color = categoryColors[category] || categoryColors[category.toLowerCase()] || '#64748B';
    button.style.setProperty('--pill-color', color);
    container.appendChild(button);
  }
}

function matchesSearch(skill) {
  if (!state.search) return true;
  const needle = state.search.toLowerCase();
  return (
    skill.name.toLowerCase().includes(needle) ||
    skill.category.toLowerCase().includes(needle) ||
    skill.description.toLowerCase().includes(needle) ||
    skill.author.toLowerCase().includes(needle) ||
    skill.tags.some((tag) => tag.toLowerCase().includes(needle)) ||
    skill.tier.toLowerCase().includes(needle) ||
    skill.tested.toLowerCase().includes(needle)
  );
}

function matchesCategory(skill) {
  return state.category === 'All' || skill.category === state.category;
}

function applyFilters() {
  state.filteredSkills = state.skills.filter((skill) => matchesSearch(skill) && matchesCategory(skill));
  updateResultsText();
  renderCategoryFilters();
  renderTable();
}

function updateResultsText() {
  const resultText = document.getElementById('resultText');
  if (!resultText) return;

  const total = state.skills.length;
  const showing = state.filteredSkills.length;
  const label = pageMode === 'community' ? 'community' : managedLabel;

  if (state.search || state.category !== 'All') {
    resultText.textContent = `Showing ${showing} of ${total} ${label} skills`;
  } else {
    resultText.textContent = `${total} ${label} skills available`;
  }
}

function renderTable() {
  const tbody = document.getElementById('skillsBody');
  const emptyState = document.getElementById('emptyState');
  if (!tbody) return;

  tbody.innerHTML = '';

  if (state.filteredSkills.length === 0) {
    if (emptyState) emptyState.hidden = false;
    return;
  }

  if (emptyState) emptyState.hidden = true;

  for (const skill of state.filteredSkills) {
    tbody.appendChild(pageMode === 'community' ? createCommunityRow(skill) : createManagedRow(skill));
  }
}

function skillNameButton(skill) {
  const button = createEl('button', {
    className: 'skill-link',
    text: skill.name,
    type: 'button',
    dataset: { skill: skill.name },
    title: 'Open skill details'
  });

  return button;
}

function createCommunityRow(skill) {
  const row = createEl('tr', {
    className: skill.featured ? 'row row--featured' : 'row'
  });

  const nameCell = createEl('td', { className: 'cell cell--skill', attrs: { 'data-label': 'Skill' } }, [
    createEl('div', { className: 'skill-stack' }, [
      createEl('div', { className: 'skill-stack__title' }, [
        skillNameButton(skill),
        skill.featured ? createBadge('Featured', 'badge badge--featured') : null
      ]),
      createEl('div', { className: 'skill-stack__meta', text: `ID: ${skill.name}` })
    ])
  ]);

  const creatorCell = createEl('td', { className: 'cell', attrs: { 'data-label': 'Creator' } }, [
    createEl('a', {
      className: 'creator-link',
      text: `@${skill.author}`,
      href: `https://github.com/${skill.author}`,
      target: '_blank',
      rel: 'noopener noreferrer'
    })
  ]);

  const categoryCell = createEl('td', { className: 'cell', attrs: { 'data-label': 'Category' } }, [createCategoryBadge(skill.category)]);

  const testedBadge = createBadge(formatTestedLabel(skill.tested), skill.tested ? 'badge badge--tested' : 'badge badge--muted');
  const testedMeta = skill.tested_note
    ? createEl('div', { className: 'cell__meta', text: skill.tested_note })
    : createEl('div', { className: 'cell__meta', text: 'No runtime test recorded' });
  const testedCell = createEl('td', { className: 'cell cell--tested', attrs: { 'data-label': 'Tested' } }, [testedBadge, testedMeta]);

  const installCell = createEl('td', { className: 'cell cell--action', attrs: { 'data-label': 'Install' } }, [
    commandButton('Copy install', commandText('install', skill), 'primary')
  ]);

  const removeCell = createEl('td', { className: 'cell cell--action', attrs: { 'data-label': 'Remove' } }, [
    commandButton('Copy remove', commandText('remove', skill), 'secondary')
  ]);

  row.append(nameCell, creatorCell, categoryCell, testedCell, installCell, removeCell);
  return row;
}

function createManagedRow(skill) {
  const row = createEl('tr', {
    className: skill.featured ? 'row row--featured' : 'row'
  });

  const nameCell = createEl('td', { className: 'cell cell--skill', attrs: { 'data-label': 'Skill' } }, [
    createEl('div', { className: 'skill-stack' }, [
      createEl('div', { className: 'skill-stack__title' }, [
        skillNameButton(skill),
        skill.featured ? createBadge('Featured', 'badge badge--featured') : null
      ]),
      createEl('div', { className: 'skill-stack__meta', text: `ID: ${skill.name}` })
    ])
  ]);

  const categoryCell = createEl('td', { className: 'cell', attrs: { 'data-label': 'Category' } }, [createCategoryBadge(skill.category)]);

  const tierMetaInfo = tierMeta[skill.tier] || tierMeta.community;
  const tierCell = createEl('td', { className: 'cell', attrs: { 'data-label': 'Tier' } }, [createBadge(tierMetaInfo.label, tierMetaInfo.className)]);

  const sourceCell = createEl('td', { className: 'cell', attrs: { 'data-label': 'Source' } }, [
    createEl('span', { className: 'source-pill', text: 'Hermes Agent' })
  ]);

  const useCell = createEl('td', { className: 'cell cell--action', attrs: { 'data-label': 'Use' } }, [
    commandButton('Copy prompt', commandText('use', skill), 'primary')
  ]);

  const inspectCell = createEl('td', { className: 'cell cell--action', attrs: { 'data-label': 'Inspect' } }, [
    commandButton('Copy inspect', commandText('inspect', skill), 'secondary')
  ]);

  row.append(nameCell, categoryCell, tierCell, sourceCell, useCell, inspectCell);
  return row;
}

function formatTestedLabel(value) {
  if (!value) return 'Not tested';
  if (value === 'schema-only') return 'Schema only';
  if (value === 'runtime') return 'Runtime tested';
  return value.replace(/-/g, ' ').replace(/\b\w/g, (m) => m.toUpperCase());
}

function commandButton(label, command, variant = 'secondary') {
  return createEl('button', {
    className: `action-button action-button--${variant}`,
    text: label,
    type: 'button',
    dataset: { command },
    title: command
  });
}

function openSkillDialog(skill) {
  const dialog = document.getElementById('skillDialog');
  const title = document.getElementById('skillDialogTitle');
  const body = document.getElementById('skillDialogBody');
  if (!dialog || !title || !body) return;

  title.textContent = skill.name;
  body.innerHTML = '';

  body.appendChild(createEl('p', { className: 'skill-dialog__description', text: skill.description }));

  const metaGrid = createEl('div', { className: 'skill-dialog__meta' });
  if (pageMode === 'community') {
    metaGrid.append(
      createMetaTile('Creator', `@${skill.author}`),
      createMetaTile('Category', skill.category),
      createMetaTile('Tested', formatTestedLabel(skill.tested))
    );
  } else {
    metaGrid.append(
      createMetaTile('Category', skill.category),
      createMetaTile('Tier', tierMeta[skill.tier]?.label || skill.tier),
      createMetaTile('Source', 'Hermes Agent')
    );
  }
  body.appendChild(metaGrid);

  if (skill.tags.length > 0) {
    const tagWrap = createEl('div', { className: 'skill-dialog__tags' });
    for (const tag of skill.tags) {
      tagWrap.appendChild(createBadge(tag, 'badge badge--tag'));
    }
    body.appendChild(createEl('div', { className: 'skill-dialog__section' }, [
      createEl('h3', { text: 'Tags' }),
      tagWrap
    ]));
  }

  const commands = createEl('div', { className: 'skill-dialog__commands' });
  if (pageMode === 'community') {
    commands.append(
      createCommandBlock('Install', commandText('install', skill)),
      createCommandBlock('Remove', commandText('remove', skill)),
      createCommandBlock('Manual fallback', commandText('manual-remove', skill))
    );

    body.appendChild(createEl('div', { className: 'skill-dialog__section' }, [
      createEl('h3', { text: 'Remove options' }),
      createEl('p', { className: 'skill-dialog__note', text: 'Use the hub uninstall command first. If the skill was copied manually, remove the local folder instead.' }),
      commands
    ]));

    if (skill.tested_note) {
      body.appendChild(createEl('p', { className: 'skill-dialog__note skill-dialog__note--strong', text: skill.tested_note }));
    }
  } else {
    commands.append(
      createCommandBlock('Invoke in-session', commandText('use', skill)),
      createCommandBlock('Inspect in terminal', commandText('inspect', skill))
    );

    body.appendChild(createEl('div', { className: 'skill-dialog__section' }, [
      createEl('h3', { text: 'Use it' }),
      createEl('p', { className: 'skill-dialog__note', text: 'Built-in skills do not need installation. Use the quick prompt to load them in Hermes, or inspect the packaged instructions.' }),
      commands
    ]));
  }

  if (typeof dialog.showModal === 'function') {
    dialog.showModal();
  } else {
    dialog.setAttribute('open', '');
  }
}

function createMetaTile(label, value) {
  return createEl('div', { className: 'meta-tile' }, [
    createEl('span', { className: 'meta-tile__label', text: label }),
    createEl('span', { className: 'meta-tile__value', text: value })
  ]);
}

function createCommandBlock(label, command) {
  const code = createEl('code', { text: command });
  const button = createEl('button', {
    className: 'button button--ghost button--small',
    text: 'Copy',
    type: 'button',
    dataset: { command }
  });

  return createEl('div', { className: 'command-block' }, [
    createEl('div', { className: 'command-block__label', text: label }),
    createEl('div', { className: 'command-block__row' }, [code, button])
  ]);
}

function setupSearch() {
  const input = document.getElementById('searchInput');
  const clearButton = document.getElementById('clearFilters');

  if (input) {
    input.addEventListener('input', (event) => {
      state.search = cleanString(event.target.value);
      applyFilters();
    });
  }

  if (clearButton) {
    clearButton.addEventListener('click', () => {
      state.search = '';
      state.category = 'All';
      if (input) input.value = '';
      applyFilters();
    });
  }
}

function setupDelegation() {
  document.addEventListener('click', async (event) => {
    const target = event.target;
    if (!(target instanceof Element)) return;

    const skillButton = target.closest('[data-skill]');
    if (skillButton) {
      const skillName = skillButton.getAttribute('data-skill');
      const skill = state.skills.find((item) => item.name === skillName);
      if (skill) openSkillDialog(skill);
      return;
    }

    const commandTarget = target.closest('[data-command]');
    if (commandTarget) {
      const command = commandTarget.getAttribute('data-command');
      if (command) {
        await copyText(command.replace(/&lt;/g, '<').replace(/&gt;/g, '>'));
      }
      return;
    }

    const chip = target.closest('[data-category]');
    if (chip) {
      state.category = chip.getAttribute('data-category') || 'All';
      applyFilters();
      return;
    }

    if (target.closest('#skillDialog') && target.id === 'skillDialog') {
      const dialog = document.getElementById('skillDialog');
      if (dialog && dialog.open) dialog.close();
    }
  });

  document.addEventListener('keydown', (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      const input = document.getElementById('searchInput');
      if (input) input.focus();
    }

    if (event.key === 'Escape') {
      const dialog = document.getElementById('skillDialog');
      if (dialog && dialog.open) {
        dialog.close();
        return;
      }
      const input = document.getElementById('searchInput');
      if (input && (state.search || state.category !== 'All')) {
        state.search = '';
        state.category = 'All';
        input.value = '';
        applyFilters();
      }
    }
  });
}

function setupDialogClose() {
  const dialog = document.getElementById('skillDialog');
  if (!dialog) return;

  dialog.addEventListener('click', (event) => {
    if (event.target === dialog && dialog.open) {
      dialog.close();
    }
  });
}

async function initialize() {
  await loadCatalog();
  updateStats();
  renderCategoryFilters();
  updateResultsText();
  renderTable();
  setupSearch();
  setupDelegation();
  setupDialogClose();
}

document.addEventListener('DOMContentLoaded', initialize);
