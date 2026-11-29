// Shared by the public site and both local worker adapters.
export const fourierObjective = 'fourier-principal-minors';
const sixRootObjective = 'six-root-conductor';
const taskPages = new Map([
  [fourierObjective, new Map([
    ['fourier-154-replay', 'order-154/replay.md'],
    ['fourier-154-prior-art', 'order-154/prior-art.md'],
    ['fourier-154-synthesis', 'order-154/synthesis.md'],
    ['fourier-14p-audit', 'family-14p/README.md']
  ])],
  [sixRootObjective, new Map([
    ['d6-proof', 'README.md'],
    ['d6-claude-replay', 'replay.md'],
    ['d6-literature', 'prior-art.md']
  ])]
]);

export function taskGuide(objective, task) {
  const page = taskPages.get(objective)?.get(task);
  return page ? 'research/' + objective + '/' + page : null;
}

export function objectiveGuides(id, config = {}) {
  const known = taskPages.has(id) || id === 'marcus-de-oliveira';
  const root = known ? 'research/' + id : null;
  const active = id && id === config.defaultObjectiveId;
  return {
    overview: (active && config.defaultObjectiveOverview) || (root && root + '/overview.md'),
    brief: (active && config.defaultObjectiveBrief) || (root && root + '/README.md')
  };
}
