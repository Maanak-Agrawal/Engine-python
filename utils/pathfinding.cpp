#include<unordered_set>
#include<unordered_map>
#include<vector>
#include<queue>
#include<cmath>
#include<algorithm>
#include<pybind11/pybind11.h>
#include<pybind11/stl.h>

namespace py = pybind11;

struct CoordHash 
{
    std::size_t operator()(const std::pair<int, int>& c) const 
    {
        return std::hash<int>()(c.first) ^ (std::hash<int>()(c.second) << 1);
    }
};

int heuristic(const std::pair<int, int>& a, const std::pair<int, int>& b) 
{
    // Manhattan distance
    return std::abs(a.first - b.first) + std::abs(a.second - b.second);
}

std::vector<std::pair<int, int>> reconstructPath(const std::unordered_map<std::pair<int, int>, std::pair<int, int>, CoordHash>& cameFrom, std::pair<int, int> current) 
{
    std::vector<std::pair<int, int>> totalPath = { current };
    while (cameFrom.find(current) != cameFrom.end())
    {
        current = cameFrom.at(current);
        totalPath.push_back(current);
    }
    std::reverse(totalPath.begin(), totalPath.end());
    return totalPath;
}

std::vector<std::pair<int, int>> aStar(const std::unordered_set<std::pair<int, int>, CoordHash>& walkable, std::pair<int, int> start, std::pair<int, int> goal) 
{
    if (walkable.find(start) == walkable.end() || walkable.find(goal) == walkable.end()) 
    {
        return {}; // can't start or end on an unwalkable tile
    }

    std::priority_queue<
        std::pair<int, std::pair<int, int>>,
        std::vector<std::pair<int, std::pair<int, int>>>,
        std::greater<>
    > openSet;

    // Track nodes in openSet to avoid duplicates
    std::unordered_set<std::pair<int, int>, CoordHash> inOpenSet;

    openSet.emplace(heuristic(start, goal), start);
    inOpenSet.insert(start);

    std::unordered_map<std::pair<int, int>, std::pair<int, int>, CoordHash> cameFrom;
    std::unordered_map<std::pair<int, int>, int, CoordHash> gScore;
    gScore[start] = 0;

    // Track closed set to avoid revisiting processed nodes
    std::unordered_set<std::pair<int, int>, CoordHash> closedSet;

    while (!openSet.empty()) 
    {
        std::pair<int, int> current = openSet.top().second;
        openSet.pop();
        inOpenSet.erase(current);

        // Skip if already processed (handles duplicate entries in priority queue)
        if (closedSet.find(current) != closedSet.end()) 
        {
            continue;
        }

        closedSet.insert(current);

        if (current == goal) 
        {
            return reconstructPath(cameFrom, current);
        }

        std::vector<std::pair<int, int>> neighbors = 
        {
            {current.first + 1, current.second},
            {current.first - 1, current.second},
            {current.first, current.second + 1},
            {current.first, current.second - 1}
        };

        for (const std::pair<int, int>& neighbor : neighbors) 
        {
            if (walkable.find(neighbor) == walkable.end()) continue;
            if (closedSet.find(neighbor) != closedSet.end()) continue;

            int tentative_gScore = gScore[current] + 1;
            
            // Use gScore.find() instead of contains() for broader compatibility
            auto gScoreIt = gScore.find(neighbor);
            if (gScoreIt == gScore.end() || tentative_gScore < gScoreIt->second) 
            {
                cameFrom[neighbor] = current;
                gScore[neighbor] = tentative_gScore;
                int fScore = tentative_gScore + heuristic(neighbor, goal);
                
                // Only add to openSet if not already there
                if (inOpenSet.find(neighbor) == inOpenSet.end()) 
                {
                    openSet.emplace(fScore, neighbor);
                    inOpenSet.insert(neighbor);
                }
            }
        }
    }

    return {}; // no path found
}

PYBIND11_MODULE(pathfinding, m) 
{
    m.doc() = "A* pathfinding algorithm implementation";
    
    m.def("aStar", &aStar, "Run A* pathfinding algorithm to find shortest path",
        py::arg("walkable"),
        py::arg("start"),
        py::arg("goal"));
}