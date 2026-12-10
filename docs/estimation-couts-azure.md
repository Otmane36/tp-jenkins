# Estimation des coûts Azure (architecture cible)

> **Important** : le TP est réalisé en local (kind). Ce document estime le coût du **même** déploiement sur Azure
> (schéma `docs/schemas/03-cible-azure.png`). Les prix unitaires ci-dessous sont des **ordres de grandeur indicatifs,
> non vérifiés à la date du rapport** : ils changent selon la région, la devise et le temps. **Avant de rendre le
> rapport, reporte les prix réels du calculateur officiel** : https://azure.microsoft.com/pricing/calculator/
> (région *West Europe*, devise EUR). Les pages tarifaires de référence : AKS
> https://azure.microsoft.com/pricing/details/kubernetes-service/ ; Container Registry
> https://azure.microsoft.com/pricing/details/container-registry/ ; machines virtuelles
> https://azure.microsoft.com/pricing/details/virtual-machines/linux/

## 1. Architecture chiffrée

| Ressource Azure | Rôle | Dimensionnement retenu |
|---|---|---|
| AKS | Cluster Kubernetes managé | Niveau de gestion **Free** (plan de contrôle sans frais, sans SLA) |
| Node pool (VM) | Exécute les pods | 2 × `Standard_B2s` (2 vCPU, 4 Go), Linux |
| Azure Container Registry | Stocke l'image `tasks-api` | Niveau **Basic** |
| Load Balancer Standard + IP publique | Exposition de l'API | 1 règle, trafic faible |
| Disques OS des nœuds | Système | 2 × 64 Go (SSD managé) |
| Supervision | Prometheus + Grafana | Option A : dans le cluster (gratuit, consomme des ressources) ; option B : Azure Monitor managé (facturé à l'ingestion) |
| Jenkins | CI/CD | Option A : conteneur sur poste ; option B : 1 VM `Standard_B2s` dédiée |

## 2. Calcul (à compléter avec les prix du calculateur)

Formule mensuelle : **coût = Σ (quantité × prix unitaire × durée)** ; un mois ≈ 730 heures.

| Ligne | Quantité | Durée | Prix unitaire (à renseigner) | Total mensuel |
|---|---|---|---|---|
| Plan de contrôle AKS (Free) | 1 | 730 h | 0 | **0** |
| VM `Standard_B2s` (nœuds) | 2 | 730 h | … €/h | … |
| Disques OS 64 Go | 2 | 1 mois | … €/mois | … |
| ACR Basic | 1 | 30 jours | … €/jour | … |
| Load Balancer Standard + règles | 1 | 730 h | … €/h | … |
| IP publique Standard | 1 | 730 h | … €/h | … |
| Trafic sortant (Internet) | ≈ 5 Go | 1 mois | … €/Go (premiers Go souvent gratuits) | … |
| Supervision (option B) | ≈ 1 Go/mois | 1 mois | … €/Go | … |
| **Total** | | | | **…** |

Repères de grandeur (indicatifs, non vérifiés) : à ce dimensionnement, l'environnement se situe en général entre **quelques dizaines
et une centaine d'euros par mois** si le cluster tourne en continu ; les deux nœuds, le Load Balancer et l'IP publique sont les postes dominants.

## 3. Scénarios

| Scénario | Description | Effet sur le coût |
|---|---|---|
| **Démo TP** | Cluster créé pour la démonstration, supprimé ensuite (`az group delete`) | Quelques euros au plus |
| **Dev/Test continu** | 2 nœuds B2s, niveau Free, supervision dans le cluster | Coût de base du tableau ci-dessus |
| **Production** | Niveau **Standard** (SLA), 3 nœuds sur zones de disponibilité, supervision managée | Plus élevé : frais par cluster + nœuds supplémentaires + ingestion de logs |

## 4. Leviers d'optimisation
1. **Arrêter** le cluster hors des heures de travail (`az aks stop` / `az aks start`) : plus de facturation des VM arrêtées.
2. Séries **B (burstable)** pour les charges faibles ; **Spot** pour les nœuds non critiques.
3. **Autoscaler** de cluster (min 1 nœud) et `HorizontalPodAutoscaler` pour ne payer que la capacité utilisée.
4. **Réservations** (1 ou 3 ans) pour les environnements permanents.
5. Limiter la rétention et le volume de logs (Azure Monitor / Log Analytics).
6. Supprimer les ressources orphelines (disques, IP publiques) ; **budget et alertes** dans Azure Cost Management.
7. Crédit gratuit Azure for Students (selon l'éligibilité de ton établissement) pour réaliser la démonstration sans frais.

## 5. Hypothèses et limites
- Région *West Europe*, Linux, pas de réservation, trafic faible, pas de stockage persistant applicatif.
- Hors périmètre : domaine DNS, certificats TLS (Let's Encrypt gratuit), sauvegardes, support payant.
- Les prix unitaires doivent être **vérifiés et datés** dans le rapport final (capture du calculateur en annexe).
