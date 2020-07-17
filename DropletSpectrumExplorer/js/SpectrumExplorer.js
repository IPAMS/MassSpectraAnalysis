//Tasks (in order; of priority):
//Update comments!
/*
 * DIA Explorer (Javascript / Web version):
 *
 * The DIA Explorer is a simple system to show measured or simulated datapoints located in a space with an arbitrary number of parameter dimensions.
 * The datapoints are located somewhere in this parameter space, every datapoint has some kind of "plot", an image which visualizes the simulation /
 * measurement result.
 *
 * The user can move around in the parameter space, in configurable parameter dimensions, with simple faders. The nearest datapoint to the actual position
 * the parameter space is shown along with its parameters.
 *
 */

/* JSON Input Data Definition:
 * This script reads a JSON file, which contains an JSON object / dictionary which represents a collection of actual DIA measurements or DIA simulations.
 * The parametes (voltages, gas flows, etc.) of the individual datapoints and a link to the actual plot of the simulation or measurement (an image) is saved
 * for every individual datapoint in the JSON input data.
 *
 * The input object has the following structure:
 * parameter_names: []  => an array of the names of the parameters, stored in the metadata array
 * active_parameter: [] => an array with the indices of the active (user accessible) parameters
 * data: [[], ...] => an array of arrays (two dimensional array) with one set of parameter values per datapoint
 *
 * There is one special parameter / datafield: "image_file", which contains the filenames of the actual plot image files.
 *
 */

/*
 * Initialization of the application:
 * Prepares datastructures, reads the input JSON file, generates parameter displays (the elements showing the parameter values of the actual measurement)
 * and generates the GUI elements to move trough the parameter space
 */
$(document).ready( function(){
    //prepare  configuration:
    //get path and set name from outside (per get parameter)
    var path = getUrlVars()["path"];
    var set = getUrlVars()["set"];
    var passedMeasurementId = getUrlVars()["measurement_id"];

    //construct filenames from the input
    var jsonInputFile = "data/"+path+"/"+set+".json"; // the file with the JSON input metadata
    //var imageBasePath = "data/"+path+"/"; //the base path of the plot image files

    //read JSON input data from server
    var data = new seDataModel(); //the data structure with all input data in it
    data.importDataFromJSON(jsonInputFile);

    var activeParams = data.getActiveParameterNames();      //the names of the active (user accessible) parameters
    var actualPos = new seParameterSpacePoint(activeParams);  //the actual position in the (user accessible) parameter space
    var actualIndex = -1;                                   //the index of the actual shown datapoint (-1 indicates no shown datapoint)
    var filterLowerPos = new seParameterSpacePoint(activeParams); //fixme: comment
    var filterUpperPos = new seParameterSpacePoint(activeParams); //fixme: comment
    for (var i=0; i<activeParams.length; i++){
        filterLowerPos.values[i] = data.getActiveMinimum(i);
        filterUpperPos.values[i] = data.getActiveMaximum(i);
    }


    //prepare spectrum plot configuration:
    var spectrumPlots = new Array();
    var plotContainer = "#spectrum-plot-container";
    var sPlot = new seSpectrumPlot(plotContainer,"testSpectralPlot",0);
    spectrumPlots.push(sPlot);


    //TODO: fixme comments
    var updatePlotFct = function(newPlotIndex) {
        var spectraBasePath = "data/"+path+"/spectra/"
        setPlots(actualIndex,newPlotIndex,data,spectraBasePath,spectrumPlots);


        for (var i=0; i<scatterPlots.length; i++){
            scatterPlots[i].deactivatePoint(actualIndex);
            scatterPlots[i].activatePoint(newPlotIndex);
        }

        //update the current url parameter with the new id:
        var newUrlParams = $.param({
            path:path,
            set:set,
            measurement_id:data.getIdFromIndex(newPlotIndex)
        });
        window.history.replaceState(null,"","./SpectrumExplorer.html?"+newUrlParams);
        actualIndex = newPlotIndex;
    }


    //Define an update callback function, which is binded to the meta data parameter sliders
    var updateSlidersFct = function() {
        //basic pattern of this function:
        //  check if the plot has changed,
        //  if yes: fire appropriate events: set a new plot

        //get the plot which is nearest in the parameter space to the actual point defined by actual positions of the GUI sliders
        var nearestIndex = findNearestIndex(data,actualPos);
        for (var i=0; i<scatterPlots.length; i++){
            scatterPlots[i].updateDistances();
        }
        if (nearestIndex != actualIndex){ //we have found a new index (a new nearest measurement), therefore we have to update the plot:
            updatePlotFct(nearestIndex);
        }
    };

    var updateFilterSlidersFct = function(lower,upper,paramIndex) {
        filterLowerPos.values[paramIndex] = lower;
        filterUpperPos.values[paramIndex] = upper;

        console.log("callback");
        console.log(filterLowerPos.diagnosePrint());
        console.log(filterUpperPos.diagnosePrint());

        //filter the data according to the filter range:
        var nParams = data.getNumberOfActiveParameters();
        var a;
        for (var i=0; i<data.nd; i++){

//                a= data.active(j);
                if (filterLowerPos.values[paramIndex] <= data.getValue(i,data.active(paramIndex)) &&
                        data.getValue(i,data.active(paramIndex)) < filterUpperPos.values[paramIndex] ){
                    data.filtered[i][0] = false; //filtered is an single valued array to pass value per reference...
                }else{
                    data.filtered[i][0] = true;
                }
        }

        for (var i=0; i<scatterPlots.length; i++){
            scatterPlots[i].updateFilter();
        }

    };


    //Add the parameter displays (gui elements which shows the actual values of the parameters) for ALL parameters (which are not hidden)
    //var hiddenParams = ["name","image_file"];
    var hiddenParams = [];

    for (var i =0; i< data.parNames.length; i++){
        if (hiddenParams.indexOf(data.parNames[i]) == -1){
            addParameterHTML(data.parNames[i]);
        }
    }

    var sliders = new Array();
    //Add GUI sliders for the user accessible parameter dimensions
    for (var i=0; i<activeParams.length;i++){
        var paramSlider = new seCustomSlider(data,actualPos,i,activeParams[i],data.apIncrements[i],updateSlidersFct,updateFilterSlidersFct);
        sliders.push(paramSlider);
    }


    //read and prepare scatter plot configuration:
    var scatterPlotsConf = data.plotConfiguration;
    var scatterPlots = new Array();

    //Define an update callback function which is binded to the scatter plots
    //(for mouse event callbacks)
    //The function processes a click event in the scatter plots bubbles
    var updateScatterPlotsFct = function(newPlotIndex) {
        updatePlotFct(newPlotIndex);
        //set the actual point to the coordinates of the new datapoint:
        for (var i=0; i<activeParams.length; i++){
            actualPos.values[i] = data.getValue(newPlotIndex,data.active(i));
            //sliders[i].unb
            sliders[i].setValueWithoutEvent(actualPos.values[i]);
            //sliders[i].slider('value',actualPos.values[i]);
            //console.log(sliders[i]);
        }
        //we have to update the distance vector:
        findNearestIndex(data,actualPos);
        for (var i=0; i<scatterPlots.length; i++){
            scatterPlots[i].updateDistances();
        }
    }

    //create scatterplots:
    for (var i=0; i<scatterPlotsConf.length; i++){
        var pc = scatterPlotsConf[i];
        var plot = new seScatterPlot(
            data,"#data-plot-container",
            pc.name,i,pc.x,pc.y,pc.color,
            updateScatterPlotsFct);

        if (scatterPlotsConf[i].active==true){
            //connect plot
            plot.connectDataCursor(pc.ax,pc.ay,actualPos);
        }

        scatterPlots.push(plot);
    }


    //init actual position
    //todo: check if id is a valid numerical id
    if (typeof passedMeasurementId !== 'undefined') {
        var newIndex = data.getIndexFromId(passedMeasurementId);
        updateScatterPlotsFct(newIndex);
    }
    else {
        for (var i=0; i<activeParams.length; i++){
            actualPos.values[i] = data.getActiveMinimum(i);
        }
        updateSlidersFct();
        //updateScatterPlotsFct(0);

    }
    //sPlot.zoomXextend();
});

// ------------------ general methods / utility methods --------------------------------------------------------------------------------

function readSpectrumAndSetSpectrumPlot(spectrumPath,spectrumFileBasename,spectrumPlot){

    //TODO: move on here
    var dataset = [];
    var dsv = d3.dsv(" ", "text/plain");
    JSZipUtils.getBinaryContent(spectrumPath+spectrumFileBasename+".zip", function(err, data) {
        if(err) {
            throw err; // or handle err
        }

        var zip = new JSZip(data);
        var spectrumText = zip.file(spectrumFileBasename+".txt").asText();
        var datasetRaw=[];
        datasetRaw = dsv.parseRows(spectrumText).map(function(row){
            return row.map(function(value,index){
                return(parseFloat(value));
            });
        });
        var dataset = [];
        for(var i = 0; i < datasetRaw.length; i++)
        {
          dataset.push([datasetRaw[i][0],datasetRaw[i][1]]);
        }


        spectrumPlot.setData(dataset);
    });
    return(dataset);
}



/**
 * Read a page's GET URL variables and return them as an associative array.
 * Source: http://jquery-howto.blogspot.de/2009/09/get-url-parameters-values-with-jquery.html
 *
 * @returns {dictionary}: a dictionary with the keys and values of the GET URL variables
 */
function getUrlVars()
{
    var vars = [], hash;
    var hashes = window.location.href.slice(window.location.href.indexOf('?') + 1).split('&');
    for(var i = 0; i < hashes.length; i++)
    {
        hash = hashes[i].split('=');
        vars.push(hash[0]);
        vars[hash[0]] = hash[1];
    }
    return vars;
}


/**
 * Gets the scaling factors from the parameter space of a data channel to the normalized parameter space;
 * (parameter_value - minimal_parameter_value) * parameter_scaling_factor gives the coordinate in the normalized / reduced parameterspace
 * (this function is a closure with a persistent scales array)
 *
 * @param {DataModel}: data, the dataobject with all measurement / experimental data in it
 */
var getScales = (
    function() {
        var scales = null;

        return (function (data) {

            var nParams = data.getNumberOfActiveParameters();
            var a = 0; // the actual active index
            var result = new Array(nParams);

            if (scales == null){ //calculate the normalization (scaling) factors for every parameter if the scales are not set yet
                scales = new Array(nParams);
                for (var i=0; i<nParams; i++){
                    a = data.active(i);
                    if (data.getActiveMaximum(i) != data.getActiveMinimum(i)) {
                        scales[i] = 1.0 / (data.getActiveMaximum(i) - data.getActiveMinimum(i));
                    }
                    else{
                        scales[i]=0;
                    }
                }
            }

            return(scales);
        });
    }
)();


/**
 * Searches the nearest measurement to a given point in the parameter space (ap) and returns its index
 *
 * @param {DataModel}: data a DataModel with the parameter data
 * @param {ParameterSpacePoint}: ap a point in the parameter space, to search the neares neighbour for
 *
 * @return {integer}: the index of the found nearest neigbour data point to the given point in the parameter space
 */
function findNearestIndex(data,ap){
    //perform a distance calculation in the normalized euclidean parameter space
    //for every single data point and search for the nearest data point
	var bestSum;
	var bestIndex;
	var sum;
	var scales = getScales(data);
	var nParams = data.getNumberOfActiveParameters();
        var a;

	for (var i=0; i<data.nd; i++){
	    //the distance in the parameter space is the sum of the distance in the individual parameter dimensions:
		sum =0;
		for (var j =0; j<nParams; j++){
		    a= data.active(j);
            sum = sum + Math.pow((
                ((ap.values[j]-data.getActiveMinimum(j))*scales[j]) -
                ((data.getValue(i,a)-data.getActiveMinimum(j))*scales[j])
            ),2);
		}

		sum = Math.sqrt(sum);
		data.distances[i][0] = sum;
		if (i == 0) {
			bestSum = sum;
			bestIndex = i;
		}
		else{
			if (bestSum > sum) {
				bestSum = sum;
				bestIndex = i;
			}
		}
	}
	return bestIndex;
}


/**
 * Adds the HTML for a parameter to the web-page
 *
 * @param {String} parameterName: the name of the parameter to add the HTML for
 */
function addParameterHTML(parameterName){
    var htmlString ="<tr>\n <td>"+parameterName+":</td>\n <td><div id=\"display_"+parameterName+"\" class=\"parameterDisplay\"></div></td>\n</tr>\n";
    $('#parameterDisplayContainer').append(htmlString);
}

/**
 * Generator for the animation stop callback functions (which are closures) for the parameter displays.
 * The returned function animates the background color of the given elemnt to white with an
 *
 * @param {Object} element the element which is animated
 * @returns {Function} the created callback function
 */
function animStopFctGenerator(element) {
    return function() {
        element.animate({
            backgroundColor: jQuery.Color( "#FFFFFF" )
        },1000);
    }
}

/**
 * Sets the plot (image) and the plot metadata displays
 *
 * @param {Integer}: oldIndex the index of the old data point (the data point which is exchanged)
 * @param {Integer}: newIndex the index of the new data point (the data point with used for the exchange)
 * @param {DataModel}: data the data model with the actual plot data
 * @param {String}: spectrumDataBasePath the base path for the spectral data
 * @param {seSpectrumPlots[]}: the array of spectrum plots which the spectra are plotted in
 */
function setPlots(oldIndex,newIndex,data,spectrumDataBasePath,spectrumPlots) {


    /*d3.csv("data/Testdaten/150622001/UVVISNIR/001.txt", function(data) {
        dataset = data.map(function(d) { return [ +d["x-coordinate"], +d["y-coordinate"] ]; });
    });*/

    //for all parameters do:
    //  udpate element with the parameter as name
    //  (the unique id of the display is the parametername)


    for (var i=0; i<data.parNames.length; i++){
        if (data.parNames[i]=="name"){
            var newName = data.getValue(newIndex,i);

            //read spectral data and create spectrum plots
            readSpectrumAndSetSpectrumPlot(spectrumDataBasePath,newName,spectrumPlots[0]);
        }

        var actualDisplay = $("#display_"+data.parNames[i]); //the actual parameter display element
        var newParamValue = data.getValue(newIndex,i); // the new value of the paramer
        //console.log(i+" "+newParamValue);

        //format the new parameter value if it is a number:
        if (typeof(newParamValue)=='number'){
            actualDisplay.text(formatNum(newParamValue));
        }else {
            actualDisplay.text(newParamValue);
        }

        if (oldIndex != -1 && data.getValue(oldIndex,i) != newParamValue ){ //oldIndex == -1 indicates that the old index is invalid (no old plot shown)
            actualDisplay.stop(true,false);
            actualDisplay.animate({
                    backgroundColor: jQuery.Color( "#FFAA00" ),
                }, 200, animStopFctGenerator(actualDisplay)
            );
        }
    }
}

/**
 * Formats the number to a standard format
 *
 * @param {Number} number the number to format
 * @return {String} the formatted number
 */
function formatNum(number){
	return number.toPrecision(3);
}
