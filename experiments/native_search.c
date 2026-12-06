/* Optional experiment kernel for the 3x3 and 9x9 boards. The Python agents
   remain the reference. All random calls match random.Random on CPython. */
#include <stdint.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT
#endif

typedef unsigned __int128 Mask;
typedef struct { uint32_t words[624]; uint32_t index; } Random;

static uint32_t draw(Random *rng) {
    if (rng->index == 624) {
        for (int i = 0; i < 624; i++) {
            uint32_t y = (rng->words[i] & 0x80000000u) | (rng->words[(i+1)%624] & 0x7fffffffu);
            rng->words[i] = rng->words[(i+397)%624] ^ (y>>1) ^ ((y&1) ? 0x9908b0dfu : 0);
        }
        rng->index = 0;
    }
    uint32_t y = rng->words[rng->index++];
    y ^= y>>11;
    y ^= (y<<7) & 0x9d2c5680u;
    y ^= (y<<15) & 0xefc60000u;
    return y ^ (y>>18);
}

static int below(Random *rng, int n) {
    int shift = __builtin_clz((unsigned)n);
    uint32_t v;
    do { v = draw(rng) >> shift; } while (v >= (unsigned)n);
    return (int)v;
}

static double uniform(Random *rng) {
    uint32_t a = draw(rng)>>5, b = draw(rng)>>6;
    return (a*67108864.0 + b) / 9007199254740992.0;
}

static Mask bit(int i) { return (Mask)1 << i; }
static int count(Mask m) {
    return __builtin_popcountll((uint64_t)m) + __builtin_popcountll((uint64_t)(m>>64));
}
static int first(Mask m) {
    uint64_t low = (uint64_t)m;
    return low ? __builtin_ctzll(low) : 64 + __builtin_ctzll((uint64_t)(m>>64));
}
static int pick(Mask m, Random *rng) {
    int n = below(rng, count(m));
    while (n-- > 0) m &= m-1;
    return first(m);
}

typedef struct {
    int side, goal, cells;
    int line[81][4], slot[81][4];
    unsigned char win[512];
    Mask threats[54][512], near[81], full;
} Geometry;
static Geometry geometries[2];

static Geometry *geometry(int side, int goal) {
    Geometry *g = &geometries[side == 9];
    if (g->side) return g;
    g->side = side; g->goal = goal; g->cells = side*side;
    g->full = bit(g->cells)-1;
    for (int mask = 0; mask < (1<<side); mask++) {
        int common = mask;
        for (int shift = 1; shift < goal; shift++) common &= mask>>shift;
        g->win[mask] = common != 0;
    }
    for (int m = 0; m < g->cells; m++) {
        int r=m/side, c=m%side;
        int lines[4] = {r, side+c, 3*side-1+r-c, 4*side-1+r+c};
        for (int d=0; d<4; d++) {
            int slot = 1<<(d==0 ? c : r);
            g->line[m][d]=lines[d]; g->slot[m][d]=slot;
            for (int mask=0; mask<(1<<side); mask++)
                if (!(mask&slot) && g->win[mask|slot]) g->threats[lines[d]][mask] |= bit(m);
        }
        for (int j=0; j<g->cells; j++)
            if (abs(r-j/side)<=1 && abs(c-j%side)<=1) g->near[m] |= bit(j);
    }
    return g;
}

typedef struct {
    uint16_t lines[2][54];
    Mask empty, threats[2], near, stones[2];
    int turn, winner;
} Position;

static void place(Position *p, const Geometry *g, int m, int track_threats) {
    int who=p->turn;
    p->turn=1-who;
    p->empty ^= bit(m);
    p->stones[who] |= bit(m);
    if (track_threats) p->near |= g->near[m];
    for (int d=0; d<4; d++) {
        int l=g->line[m][d];
        int mask=(p->lines[who][l] |= g->slot[m][d]);
        if (g->win[mask]) p->winner=who+1;
        if (track_threats) p->threats[who] |= g->threats[l][mask];
    }
}

enum { RANDOM, HEURISTIC, EPSILON };
enum { STANDARD, NO_SQRT, NO_LOG, DECAY, TUNED, BIAS };

static int simulate(Position *p, const Geometry *g, Random *rng, int policy) {
    if (p->winner || !p->empty) return p->winner;
    if (policy == RANDOM) {
        int moves[81], n=0;
        for (Mask m=p->empty; m; m&=m-1) moves[n++]=first(m);
        for (int i=n-1; i>0; i--) {
            int j=below(rng,i+1), tmp=moves[i]; moves[i]=moves[j]; moves[j]=tmp;
        }
        for (int i=0; i<n && !p->winner; i++) place(p,g,moves[i],0);
    } else {
        while (p->empty && !p->winner) {
            Mask wins=p->threats[p->turn]&p->empty, blocks=p->threats[1-p->turn]&p->empty;
            int m;
            if (policy==EPSILON && uniform(rng)<0.2) m=pick(p->empty,rng);
            else if (wins) m=first(wins);
            else if (blocks) m=first(blocks);
            else {
                Mask near=p->near&p->empty;
                if (p->empty==g->full) near=bit(g->cells/2);
                m=pick(near ? near : p->empty,rng);
            }
            place(p,g,m,1);
        }
    }
    return p->winner;
}

static double prior(const Position *p, const Geometry *g, int who) {
    const int weights[]={0,0,1,4,16,0};
    int score=0, width=(1<<g->goal)-1;
    for (int d=0; d<4; d++) {
        for (int m=0; m<g->cells; m++) {
            int r=m/g->side,c=m%g->side,last=g->goal-1;
            if ((d!=0 && r+last>=g->side) || ((d==0 || d==2) && c+last>=g->side) ||
                (d==3 && c<last)) continue;
            int l=g->line[m][d], shift=d==0 ? c : r;
            int a=__builtin_popcount((p->lines[who][l]>>shift)&width);
            int b=__builtin_popcount((p->lines[1-who][l]>>shift)&width);
            if (!b) score+=weights[a];
            else if (!a) score-=weights[b];
        }
    }
    return (1.0+(double)score/(abs(score)+1))/2;
}

typedef struct {
    Mask untried;
    int parent, head, tail, next, move, player, visits;
    double reward, squares, bias;
} TreeNode;

static int select_child(const TreeNode *nodes, int id, double c, int variant, int budget) {
    const TreeNode *parent=&nodes[id];
    double log_n=log((double)parent->visits), best=-INFINITY;
    int chosen=parent->head;
    if (variant==DECAY) c*=1.0-(double)nodes[0].visits/(budget>1 ? budget-1 : 1);
    for (int i=parent->head; i; i=nodes[i].next) {
        const TreeNode *child=&nodes[i];
        double n=child->visits, mean=child->reward/n, ratio=log_n/n, bonus;
        if (variant==NO_SQRT) bonus=c*ratio;
        else if (variant==NO_LOG) bonus=c*sqrt(parent->visits/n);
        else if (variant==TUNED) {
            double variance=child->squares/n-mean*mean+sqrt(2*ratio);
            bonus=c*sqrt(ratio*fmin(0.25,variance));
        } else bonus=c*sqrt(ratio);
        double value=mean+bonus;
        if (variant==BIAS) value+=child->bias/(n+1);
        if (value>best) { best=value; chosen=i; }
    }
    return chosen;
}

typedef struct { int move, visits; double reward; } RootRow;

EXPORT int search(const unsigned char *board, int side, int goal, int turn, int budget,
                  double c, int policy, int variant, Random *rng, RootRow *rows,
                  int *row_count, double *root_reward) {
    if (!((side==3 && goal==3) || (side==9 && goal==5)) || budget<1) return -1;
    Geometry *g=geometry(side,goal);
    Position start={0};
    start.empty=g->full;
    for (int m=0; m<g->cells; m++) if (board[m]) {
        start.turn=board[m]-1; place(&start,g,m,policy!=RANDOM);
    }
    start.turn=turn-1;
    if (!start.empty || start.winner) return -1;
    TreeNode *nodes=calloc((size_t)budget+1,sizeof(TreeNode));
    if (!nodes) return -1;
    int used=1;
    nodes[0].parent=-1; nodes[0].player=3-turn; nodes[0].untried=start.empty;
    for (int it=0; it<budget; it++) {
        Position p=start;
        int id=0;
        while (!nodes[id].untried && nodes[id].head) {
            id=select_child(nodes,id,c,variant,budget);
            place(&p,g,nodes[id].move,policy!=RANDOM);
        }
        if (nodes[id].untried) {
            TreeNode *parent=&nodes[id];
            int move=pick(parent->untried,rng), child_id=used++;
            parent->untried ^= bit(move);
            TreeNode *child=&nodes[child_id];
            child->parent=id; child->move=move; child->player=p.turn+1;
            place(&p,g,move,policy!=RANDOM);
            child->untried=p.winner ? 0 : p.empty;
            if (variant==BIAS) child->bias=prior(&p,g,child->player-1);
            if (parent->tail) nodes[parent->tail].next=child_id;
            else parent->head=child_id;
            parent->tail=child_id; id=child_id;
        }
        int winner=simulate(&p,g,rng,policy);
        for (; id>=0; id=nodes[id].parent) {
            TreeNode *node=&nodes[id];
            double reward=winner ? (winner==node->player) : 0.5;
            node->visits++; node->reward+=reward;
            if (variant==TUNED) node->squares+=reward*reward;
        }
    }
    *row_count=0; *root_reward=nodes[0].reward;
    for (int i=nodes[0].head; i; i=nodes[i].next) {
        rows[(*row_count)++]=(RootRow){nodes[i].move,nodes[i].visits,nodes[i].reward};
    }
    free(nodes);
    return used;
}
