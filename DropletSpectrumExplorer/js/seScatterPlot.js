/******************************************************************************************************/
/** Scatter Plot: 
 *  A simple D3.js based scatter plot with update functionality
 */

/**
 * Class constructor
 * Creates and returns a new scatter plot (with D3.js) 
 *
 * @param {DataModel}: dataModel data a DataModel with the measurement data in it 
 * @param {String}: plotContainer the name of the plot container (typically a div element id)
 * @param {String}: plotName the name of the new plot (for the id attribute)
 * @param {Integer}: plotIndex the index of the plot to generate (used for plot row generation)
 * @param {Integer}: pIndexX the index of the parameter on the x axis of the plot
 * @param {Integer}: pIndexY the index of the parameter on the y axis of the plot 
 * @param {Integer}: colorIndex: the index of the parameter on the color axis of the plot 
 * @param {Function}: clickCallbackFct a function which is called when the bubbles are clicked
 *
 * @returns {jqPlot}: the resulting plot 
 * TODO: create an event handling mechanism for the actual point markers in the plot 
 * (the plot should receive and change the position of the markers) 
 */ 
function seScatterPlot(dataModel,plotContainer,plotName,plotIndex,pIndexX,pIndexY,colorIndex,clickCallbackFct){
    this.dataModel = dataModel; 
    this.pointData = this.dataModel.getXYZDimensionData(pIndexX,pIndexY,colorIndex);
    this.pIndexX = pIndexX; 
    this.pIndexY = pIndexY;
    var margin = {top: 20, right: 30, bottom: 30, left: 60};
    var width = 190 - margin.left - margin.right;
    var height = 190 - margin.top - margin.bottom;
    this.width= width; 
    this.height= height; 

    var x = d3.scale.linear()
        .range([0, width]);
    this.x = x;
    
    var y = d3.scale.linear()
        .range([height, 0]);
    this.y = y; 
    
    
    var xAxis = d3.svg.axis()
        .scale(this.x)
        .orient("bottom")
        .ticks(2)
        .tickFormat(d3.format("3.2g"));
    
    var yAxis = d3.svg.axis()
        .scale(this.y)
        .orient("left")
        .ticks(5)
        .tickFormat(d3.format("3.2g"));
        
    //add a plot row for every second slider 
    if (plotIndex  % 5 == 0){
        d3.select(plotContainer).append("div")
            .attr("class","plot-row");
    }
    
    
    //select last plot row: 
    var plotRow = d3.select( d3.selectAll(".plot-row")[0].pop() );
    var plotSubContainer = plotRow.append("div")
        .attr("id","plotSubContainer_"+plotName)
        .attr("class","plot-sub-container");
        //.style("height","400px")
        //.style("width","400px");
    
    console.log(this.width); //remove me
    this.svg = plotSubContainer.append("svg")
        .attr("width", width + margin.left + margin.right)
        .attr("height", height + margin.top + margin.bottom)
      .append("g")
        .attr("transform", "translate(" + margin.left + "," + margin.top + ")");
        
    this.x.domain(d3.extent(this.pointData, function(d) { return d.x; })).nice();
    this.y.domain(d3.extent(this.pointData, function(d) { return d.y; })).nice();
    var bubbleColorFct = d3.scale.linear()
        .domain(d3.extent(this.pointData, function(d) { return d.z; }))
        .range(["#111155", "#FF4444"]);
    for (var i=0; i<this.pointData.length;i++){
        if (colorIndex == -1){
            this.pointData[i].color = "lightblue"
        }
        else{
            this.pointData[i].color = bubbleColorFct(this.pointData[i].z);
        }
    }
    
    this.svg.append("g")
          .attr("class", "x axis")
          .attr("transform", "translate(0," + height + ")")
          .call(xAxis)
        .append("text")
          .attr("class", "label")
          .attr("x", width)
          .attr("y", -6)
          .style("text-anchor", "end")
          .text(this.dataModel.getParameterName(pIndexX));
    
    this.svg.append("g")
        .attr("class", "y axis")
        .call(yAxis)
      .append("text")
        .attr("class", "label")
        .attr("transform", "rotate(-90)")
        .attr("y", +6)
        .attr("dy", ".71em")
        .style("text-anchor", "end")
        .text(this.dataModel.getParameterName(pIndexY));
      
    this.svg.selectAll(".bubbles")
        .data(this.pointData)
        .enter().append("circle")
        .attr("class", "dot")
        .attr("r", 5)
        .attr("cx", function(d) { return x(d.x); })
        .attr("cy", function(d) { return y(d.y); })
        .style("fill",function(d) { return d.color; })
        .on("click",function(d) { clickCallbackFct(d.index); });
}


seScatterPlot.prototype= {
    x: null, y:null, //the scale objects for x and y direction
    width: null, height:null,
    connected: false, //flag if the plot is "connected" to the current point in parameter space
    apIndexX: null, apIndexY: null, //the indices of the active parameters in x and y direction
    // (if the plot is "connected" and shows a cursor reflecting the crrent position in parameter space)
     
    dataModel: null, //the data model with the source data for this plot
    actualPoint: null, //the point in parameter space of the slider "cursor"
    svg: null, //the svg rendering context
    pointData: null, // the point data vector for this bubble plot
    
    /**
     * 
     * @param {ParameterSpacePoint}: actualPoint the parameter space point with contains the actual positions of the sliders
     */    
    connectDataCursor: function(apIndexX,apIndexY,actualPoint){
        this.connected = true; 
        this.actualPoint= actualPoint; 
        this.apIndexX = apIndexX; 
        this.apIndexY = apIndexY;
        
        //create cursor shapes: 
        this.svg.append("rect")
        .attr("x", 0)
        .attr("y", 0)
        .attr("rx", 2)
        .attr("yx", 2)
        .attr("width", 2)
        .attr("height", this.height)        
        .attr("class", "data-cursor")
        .attr("class", "cursor-x")
        .style("fill","black")
        .style("opacity",0.3);

        this.svg.append("rect")
        .attr("x", 0)
        .attr("y", 0)
        .attr("rx", 2)
        .attr("yx", 2)
        .attr("width", this.width)
        .attr("height", 2)
        .attr("class", "data-cursor")        
        .attr("class", "cursor-y")
        .style("fill","black")
        .style("opacity",0.3);         
    },
    
    
    
    /**
     */
    updateDistances: function(){
        var circles = this.svg.selectAll("circle");
       
 /*       
        circles.filter(function(d) {return d.distance>0.8})
        .attr("visibility","hidden");
*/
        /*circles.filter(function(d) {
            console.log(d);
            return d.distance<0.8})
        .attr("visibility","visible")
        .style("opacity", function(d) {return 1-d.distance});
        */

        if (this.connected){
            this.updateCursor();
        }
    },  
    
    updateFilter: function(){
        var circles = this.svg.selectAll("circle");
        circles.filter(function(d) {
            return d.filtered[0]})
            .attr("visibility","hidden");
        circles.filter(function(d) {
            return !d.filtered[0]})
            .attr("visibility","visible");
    },
    
    updateCursor: function(){
        this.svg.select(".cursor-x")
        .attr("x", this.x(this.actualPoint.values[this.apIndexX]));
        this.svg.select(".cursor-y")
        .attr("y", this.y(this.actualPoint.values[this.apIndexY]));
    },
    
    activatePoint: function(index){
        this.svg.selectAll("circle")
        .select(function(d, i) { return d.index==index ? this : null; })
        .transition()
        .duration(1000)
        .attr("r", 10)
        .style("fill","red");
    },
    
    deactivatePoint: function(index){

        var color = "white";
        if (index != -1 ){
            color = this.pointData[index].color;
        }
        this.svg.selectAll("circle")
        .select(function(d, i) { return d.index==index ? this : null; })
        .transition()
        .duration(1000)
        .attr("r", 5)
        .style("fill",color);
    }
}
/******************************************************************************************************/