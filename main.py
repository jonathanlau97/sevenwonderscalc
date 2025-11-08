import streamlit as st

# Page config
st.set_page_config(page_title="7 Wonders Calculator", page_icon="🏛️", layout="wide")

# Initialize session state
if 'num_players' not in st.session_state:
    st.session_state.num_players = 3

if 'players' not in st.session_state:
    st.session_state.players = []
    for i in range(7):
        st.session_state.players.append({
            'name': f'Player {i+1}',
            'military_victories': 0,
            'military_defeats': 0,
            'treasury': 0,
            'wonder': 0,
            'civilian': 0,
            'science_tablet': 0,
            'science_compass': 0,
            'science_gear': 0,
            'guilds': [],
            'guild_counts': {},
            'yellow_cards': [],
            'yellow_counts': {}
        })

# Guild definitions
GUILDS = [
    {'id': 'workers', 'name': 'Workers Guild', 'desc': '1pt per brown card (you + neighbors)', 'multiplier': 1},
    {'id': 'craftsmen', 'name': 'Craftsmens Guild', 'desc': '2pts per gray card (you + neighbors)', 'multiplier': 2},
    {'id': 'traders', 'name': 'Traders Guild', 'desc': '1pt per yellow card (you + neighbors)', 'multiplier': 1},
    {'id': 'philosophers', 'name': 'Philosophers Guild', 'desc': '1pt per green card (you + neighbors)', 'multiplier': 1},
    {'id': 'spies', 'name': 'Spies Guild', 'desc': '1pt per military victory (you + neighbors)', 'multiplier': 1},
    {'id': 'magistrates', 'name': 'Magistrates Guild', 'desc': '1pt per blue card (you + neighbors)', 'multiplier': 1},
    {'id': 'shipowners', 'name': 'Shipowners Guild', 'desc': '1pt per brown/gray/purple (you only)', 'multiplier': 1},
    {'id': 'builders', 'name': 'Builders Guild', 'desc': '1pt per wonder stage (you + neighbors)', 'multiplier': 1},
    {'id': 'strategists', 'name': 'Strategists Guild', 'desc': '1pt per defeat token (neighbors only)', 'multiplier': 1},
]

YELLOW_VP_CARDS = [
    {'id': 'haven', 'name': 'Haven', 'desc': '1pt per brown card (you only)', 'multiplier': 1},
    {'id': 'lighthouse', 'name': 'Lighthouse', 'desc': '1pt per yellow card (you only)', 'multiplier': 1},
    {'id': 'chamber', 'name': 'Chamber of Commerce', 'desc': '2pts per gray card (you only)', 'multiplier': 2},
    {'id': 'arena', 'name': 'Arena', 'desc': '1pt per wonder stage (you only)', 'multiplier': 1},
]

# Calculation functions
def calculate_military(player):
    return player['military_victories'] - player['military_defeats']

def calculate_treasury(player):
    return player['treasury'] // 3

def calculate_science(player):
    t = player['science_tablet']
    c = player['science_compass']
    g = player['science_gear']
    sets = min(t, c, g)
    return (t*t) + (c*c) + (g*g) + (sets * 7)

def calculate_guilds(player):
    total = 0
    for guild_id in player['guilds']:
        guild = next((g for g in GUILDS if g['id'] == guild_id), None)
        if guild:
            count = player['guild_counts'].get(guild_id, 0)
            total += count * guild['multiplier']
    return total

def calculate_yellow_vp(player):
    total = 0
    for card_id in player['yellow_cards']:
        card = next((c for c in YELLOW_VP_CARDS if c['id'] == card_id), None)
        if card:
            count = player['yellow_counts'].get(card_id, 0)
            total += count * card['multiplier']
    return total

def calculate_total(player):
    return (calculate_military(player) + 
            calculate_treasury(player) + 
            player['wonder'] + 
            player['civilian'] + 
            calculate_science(player) + 
            calculate_guilds(player) +
            calculate_yellow_vp(player))

# Header
st.title("🏛️ 7 Wonders Score Calculator")

# Number of players selector
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    num_players = st.selectbox("Number of Players", options=[3, 4, 5, 6, 7], index=0)
    st.session_state.num_players = num_players

# Player tabs
tabs = st.tabs([f"{st.session_state.players[i]['name']} ({calculate_total(st.session_state.players[i])} pts)" 
                for i in range(num_players)])

for idx, tab in enumerate(tabs):
    with tab:
        player = st.session_state.players[idx]
        
        # Player name
        player['name'] = st.text_input("Player Name", value=player['name'], key=f"name_{idx}")
        
        st.markdown("---")
        
        # Military
        with st.expander(f"⚔️ Military ({calculate_military(player)} pts)", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                player['military_victories'] = st.number_input("Victory Tokens", min_value=0, value=player['military_victories'], key=f"mil_vic_{idx}")
            with col2:
                player['military_defeats'] = st.number_input("Defeat Tokens (-1 each)", min_value=0, value=player['military_defeats'], key=f"mil_def_{idx}")
        
        # Treasury
        with st.expander(f"💰 Treasury ({calculate_treasury(player)} pts)", expanded=True):
            player['treasury'] = st.number_input("Coins (÷3 for points)", min_value=0, value=player['treasury'], key=f"treasury_{idx}")
        
        # Wonder
        with st.expander(f"🏛️ Wonder Stages ({player['wonder']} pts)", expanded=True):
            player['wonder'] = st.number_input("Total Wonder Points", min_value=0, value=player['wonder'], key=f"wonder_{idx}")
        
        # Civilian
        with st.expander(f"🏘️ Civilian - Blue Cards ({player['civilian']} pts)", expanded=True):
            player['civilian'] = st.number_input("Total Civilian Points", min_value=0, value=player['civilian'], key=f"civilian_{idx}")
        
        # Science
        science_score = calculate_science(player)
        with st.expander(f"🔬 Science - Green Cards ({science_score} pts)", expanded=True):
            col1, col2, col3 = st.columns(3)
            with col1:
                player['science_tablet'] = st.number_input("📜 Tablets", min_value=0, value=player['science_tablet'], key=f"tablet_{idx}")
            with col2:
                player['science_compass'] = st.number_input("📐 Compasses", min_value=0, value=player['science_compass'], key=f"compass_{idx}")
            with col3:
                player['science_gear'] = st.number_input("⚙️ Gears", min_value=0, value=player['science_gear'], key=f"gear_{idx}")
            
            st.caption(f"Formula: {player['science_tablet']}² + {player['science_compass']}² + {player['science_gear']}² + {min(player['science_tablet'], player['science_compass'], player['science_gear'])}×7 = {science_score}")
        
        # Commercial (Yellow VP Cards)
        yellow_score = calculate_yellow_vp(player)
        with st.expander(f"🏪 Commercial VP - Yellow Cards ({yellow_score} pts)", expanded=False):
            st.write("**Select yellow cards that give victory points:**")
            for card in YELLOW_VP_CARDS:
                is_selected = card['id'] in player['yellow_cards']
                selected = st.checkbox(f"{card['name']} - {card['desc']}", value=is_selected, key=f"yellow_{card['id']}_{idx}")
                
                if selected and not is_selected:
                    player['yellow_cards'].append(card['id'])
                elif not selected and is_selected:
                    player['yellow_cards'].remove(card['id'])
                    if card['id'] in player['yellow_counts']:
                        del player['yellow_counts'][card['id']]
                
                if selected:
                    player['yellow_counts'][card['id']] = st.number_input(
                        f"Count for {card['name']}", 
                        min_value=0, 
                        value=player['yellow_counts'].get(card['id'], 0),
                        key=f"yellow_count_{card['id']}_{idx}"
                    )
        
        # Guilds
        guild_score = calculate_guilds(player)
        with st.expander(f"🏺 Guilds - Purple Cards ({guild_score} pts)", expanded=False):
            st.write("**Select guild cards and enter counts:**")
            for guild in GUILDS:
                is_selected = guild['id'] in player['guilds']
                selected = st.checkbox(f"{guild['name']} - {guild['desc']}", value=is_selected, key=f"guild_{guild['id']}_{idx}")
                
                if selected and not is_selected:
                    player['guilds'].append(guild['id'])
                elif not selected and is_selected:
                    player['guilds'].remove(guild['id'])
                    if guild['id'] in player['guild_counts']:
                        del player['guild_counts'][guild['id']]
                
                if selected:
                    player['guild_counts'][guild['id']] = st.number_input(
                        f"Count for {guild['name']}", 
                        min_value=0, 
                        value=player['guild_counts'].get(guild['id'], 0),
                        key=f"guild_count_{guild['id']}_{idx}"
                    )
        
        # Total for this player
        st.markdown("---")
        total = calculate_total(player)
        st.markdown(f"## 🏆 Total Score: **{total}** points")

# Final Standings
st.markdown("---")
st.header("🏆 Final Standings")

# Get active players and sort by score
active_players = [(i, st.session_state.players[i]) for i in range(num_players)]
sorted_players = sorted(active_players, key=lambda x: calculate_total(x[1]), reverse=True)

for rank, (idx, player) in enumerate(sorted_players, 1):
    total = calculate_total(player)
    medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"{rank}."
    
    if rank == 1:
        st.success(f"{medal} **{player['name']}** - {total} points")
    elif rank == 2:
        st.info(f"{medal} **{player['name']}** - {total} points")
    elif rank == 3:
        st.warning(f"{medal} **{player['name']}** - {total} points")
    else:
        st.write(f"{medal} **{player['name']}** - {total} points")
