# Dados e proveniência do W2

O JSON primário identifica uma rodada pela hora sintética, preservada sem conversão de fuso. A tabela de mensagens usa message_id. A tabela de presenças usa (hour, agent_id). Cada mensagem e cada presença aponta para uma rodada. O contexto ambiental é um objeto por rodada, com listas de comprimento variável. O JSON Pointer identifica a posição na versão do membro fixada pelo SHA-256.

As 912 mensagens reutilizam os 11 campos equivalentes de mc1_msgs.json do Maritaca, conferidos campo a campo e por rodada com o original. Os quatro derivados do Maritaca ficam disponíveis no pacote histórico. A extração de contexto e participantes vem diretamente do JSON oficial. O teste reconstrói os objetos primários nas 912 mensagens e 100 presenças. Nesta base, os dois conjuntos de pares rodada/agente coincidem. Presença declarada e autoria de comunicação são observações distintas.

Perfil calculado sobre os objetos-pai presentes. Uma lista vazia preserva um valor observado. Os campos ausentes e os nulos explícitos têm contadores próprios. Os valores de mercado conservam a representação textual.

## rounds (23 linhas)

| Campo | Tipos e frequências | Pais | Ausentes | Nulos | Listas vazias |
|---|---|---:|---:|---:|---:|
| /environment_context | dict (23) | 23 | 0 | 0 | 0 |
| /environment_context/agents_unavailable | list (23) | 23 | 0 | 0 | 21 |
| /environment_context/critical_deadlines | list (23) | 23 | 0 | 0 | 18 |
| /environment_context/event_headline | str (23) | 23 | 0 | 0 | 0 |
| /environment_context/event_narrative | str (23) | 23 | 0 | 0 | 0 |
| /environment_context/external_actor_actions | list (23) | 23 | 0 | 0 | 11 |
| /environment_context/market_snapshot | dict (23) | 23 | 0 | 0 | 0 |
| /environment_context/market_snapshot/percent_change | str (17), NoneType (6) | 23 | 0 | 6 | 0 |
| /environment_context/market_snapshot/sentiment | str (23) | 23 | 0 | 0 | 0 |
| /environment_context/market_snapshot/stock_price | str (18), NoneType (5) | 23 | 0 | 5 | 0 |
| /environment_context/market_snapshot/trending_hashtags | list (23) | 23 | 0 | 0 | 15 |
| /environment_context/media_events | list (23) | 23 | 0 | 0 | 16 |
| /environment_context/news | list (23) | 23 | 0 | 0 | 5 |
| /environment_context/social_manager_alerts | list (23) | 23 | 0 | 0 | 13 |
| /environment_context/social_state | str (17), NoneType (6) | 23 | 0 | 6 | 0 |
| /hour | str (23) | 23 | 0 | 0 | 0 |
| /pointer | str (23) | 23 | 0 | 0 | 0 |

## participants (100 linhas)

| Campo | Tipos e frequências | Pais | Ausentes | Nulos | Listas vazias |
|---|---|---:|---:|---:|---:|
| /agent_id | str (100) | 100 | 0 | 0 | 0 |
| /agent_label | str (100) | 100 | 0 | 0 | 0 |
| /agent_role | str (100) | 100 | 0 | 0 | 0 |
| /agent_round_metadata | dict (100) | 100 | 0 | 0 | 0 |
| /agent_round_metadata/action_classification | NoneType (68), str (32) | 100 | 0 | 68 | 0 |
| /agent_round_metadata/sentiment_at_turn | NoneType (68), str (32) | 100 | 0 | 68 | 0 |
| /declared_action | NoneType (68), str (32) | 100 | 0 | 68 | 0 |
| /hour | str (100) | 100 | 0 | 0 | 0 |
| /pointer | str (100) | 100 | 0 | 0 | 0 |

## messages (912 linhas)

| Campo | Tipos e frequências | Pais | Ausentes | Nulos | Listas vazias |
|---|---|---:|---:|---:|---:|
| /agent_id | str (912) | 912 | 0 | 0 | 0 |
| /agent_label | str (912) | 912 | 0 | 0 | 0 |
| /agent_role | str (912) | 912 | 0 | 0 | 0 |
| /channel | str (912) | 912 | 0 | 0 | 0 |
| /content | str (912) | 912 | 0 | 0 | 0 |
| /hour | str (912) | 912 | 0 | 0 | 0 |
| /internal_state | dict (86), NoneType (826) | 912 | 0 | 826 | 0 |
| /internal_state/deliberating | str (61), NoneType (25) | 86 | 0 | 25 | 0 |
| /internal_state/rationalizing | NoneType (80), str (6) | 86 | 0 | 80 | 0 |
| /internal_state/reacting | NoneType (67), str (19) | 86 | 0 | 67 | 0 |
| /message_id | str (912) | 912 | 0 | 0 | 0 |
| /message_type | str (912) | 912 | 0 | 0 | 0 |
| /pointer | str (912) | 912 | 0 | 0 | 0 |
| /recipients | list (912) | 912 | 0 | 0 | 194 |
| /responding_to | NoneType (163), str (749) | 912 | 0 | 163 | 0 |
| /timestamp | str (912) | 912 | 0 | 0 | 0 |
